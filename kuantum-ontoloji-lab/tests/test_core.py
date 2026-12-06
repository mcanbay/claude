import math

import numpy as np
import pytest
import qutip
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Statevector

from qlab import analysis as A
from qlab import measurement as M
from qlab.config import BasisSpec, ConfigError, NoiseSpec, StateSpec
from qlab.exact import BranchLimitError, ideal_distribution
from qlab.noise import apply_idle_relaxation, build_noise_model
from qlab.states import preparation_circuit
from qlab.stats import chi_square_gof, chi_square_homogeneity, hellinger_fidelity, total_variation_distance


# --- ölçüm -------------------------------------------------------------
@pytest.mark.parametrize("basis,state", [("X", (math.pi / 2, 0.0)), ("Y", (math.pi / 2, math.pi / 2)), ("Z", (0.0, 0.0))])
def test_basis_eigenstate_gives_deterministic_zero(basis, state):
    prep = preparation_circuit(StateSpec("product", *state), 2)
    dist = ideal_distribution(M.measured_circuit(prep, BasisSpec(basis)))
    assert dist == pytest.approx({"00": 1.0})


def test_custom_basis_direction():
    th, ph = 1.1, 2.3
    prep = preparation_circuit(StateSpec("product", th, ph), 1)
    assert ideal_distribution(M.measured_circuit(prep, BasisSpec("custom", th, ph)))["0"] == pytest.approx(1.0)
    # ortogonal yön → kesin 1
    d = ideal_distribution(M.measured_circuit(prep, BasisSpec("custom", math.pi - th, ph + math.pi)))
    assert d.get("1", 0) == pytest.approx(1.0)


def test_relative_phase_visible_only_off_z():
    for phi in (0.0, 1.0, 2.5):
        prep = preparation_circuit(StateSpec("product", math.pi / 2, phi), 1)
        assert ideal_distribution(M.measured_circuit(prep, BasisSpec("Z")))["0"] == pytest.approx(0.5)
        assert ideal_distribution(M.measured_circuit(prep, BasisSpec("X"))).get("0", 0) == pytest.approx((1 + math.cos(phi)) / 2)


def test_parity_and_marginals():
    d = {"00": 40, "11": 40, "01": 10, "10": 10}
    assert M.parity_expectation(d) == pytest.approx(0.6)
    assert M.marginal(d, [0]) == {"0": 50, "1": 50}
    assert M.bit("10", 0) == 0 and M.bit("10", 1) == 1
    assert M.prob_all_zero(d, [0, 1]) == pytest.approx(0.4)
    assert M.shannon_entropy({"0": 0.5, "1": 0.5}) == pytest.approx(1.0)


# --- kesin dağılım -------------------------------------------------------
def test_ideal_distribution_matches_aer(ideal):
    qc = QuantumCircuit(QuantumRegister(3, "q"), ClassicalRegister(3, "c"))
    qc.h(0); qc.cry(1.0, 0, 1); qc.rx(0.7, 2); qc.cx(1, 2); qc.measure([0, 1, 2], [0, 1, 2])
    th = ideal_distribution(qc)
    res = ideal.run([qc], 200_000, seed=1).counts[0]
    assert total_variation_distance(res, th) < 0.01


def test_ideal_distribution_mid_circuit_and_if_test():
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(2, "c"))
    qc.h(1); qc.measure(1, 1)
    with qc.if_test((qc.clbits[1], 1)):
        qc.x(0)
    qc.measure(0, 0)
    assert ideal_distribution(qc) == pytest.approx({"00": 0.5, "11": 0.5})
    qc2 = QuantumCircuit(1, 1); qc2.h(0); qc2.reset(0); qc2.measure(0, 0)
    assert ideal_distribution(qc2) == pytest.approx({"0": 1.0})


def test_branch_limit():
    qc = QuantumCircuit(1, 14)
    for k in range(14):
        qc.h(0); qc.measure(0, k)
    with pytest.raises(BranchLimitError):
        ideal_distribution(qc, max_branches=1000)


# --- analiz --------------------------------------------------------------
def bell():
    return Statevector(np.array([1, 0, 0, 1]) / math.sqrt(2))


def test_entanglement_measures_bell_and_product():
    assert A.concurrence(bell()) == pytest.approx(1.0, abs=1e-6)
    assert A.negativity(bell(), [0]) == pytest.approx(0.5, abs=1e-9)
    assert A.entanglement_entropy(bell(), [0]) == pytest.approx(1.0)
    prod = Statevector(np.kron([1, 1], [1, 0]) / math.sqrt(2))
    assert A.concurrence(prod) == pytest.approx(0.0, abs=1e-6)
    assert A.negativity(prod, [0]) == pytest.approx(0.0, abs=1e-9)


def test_partial_transpose_matches_qutip():
    rng = np.random.default_rng(3)
    m = rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))
    rho = m @ m.conj().T
    rho /= np.trace(rho)
    for sub in ([0], [1], [2], [0, 2]):
        ours = A.partial_transpose(rho, sub)
        mask = [1 if q in sub else 0 for q in range(3)]  # to_qutip: alt sistem k ↔ qubit k
        ref = qutip.partial_transpose(A.to_qutip(rho), mask).full()
        # karşılaştırma: aynı özdeğerler (sıralama/endian farkından bağımsız)
        np.testing.assert_allclose(np.sort(np.linalg.eigvalsh(ours)), np.sort(np.linalg.eigvalsh(ref)), atol=1e-10)


def test_purity_entropy_coherence_bloch():
    plus = Statevector(np.array([1, 1]) / math.sqrt(2))
    assert A.purity(plus) == pytest.approx(1)
    assert A.l1_coherence(plus) == pytest.approx(1)
    mixed = A.dephase(plus)
    assert A.purity(mixed) == pytest.approx(0.5)
    assert A.von_neumann_entropy(mixed) == pytest.approx(1)
    assert A.relative_entropy_coherence(plus) == pytest.approx(1)
    assert A.bloch_vector(plus) == pytest.approx((1, 0, 0))
    assert A.bloch_vectors(bell()) == [pytest.approx((0, 0, 0))] * 2


# --- istatistik ----------------------------------------------------------
def test_stats():
    assert total_variation_distance({"0": 1}, {"1": 1}) == 1
    assert hellinger_fidelity({"0": 5, "1": 5}, {"0": 0.5, "1": 0.5}) == pytest.approx(1)
    assert chi_square_gof({"0": 500, "1": 500}, {"0": 0.5, "1": 0.5})["p_value"] == pytest.approx(1)
    assert chi_square_gof({"0": 900, "1": 100}, {"0": 0.5, "1": 0.5})["p_value"] < 1e-10
    assert chi_square_gof({"0": 999, "1": 1}, {"0": 1.0})["p_value"] == 0.0
    assert chi_square_homogeneity({"0": 50, "1": 50}, {"0": 50, "1": 50})["p_value"] == pytest.approx(1)


# --- gürültü -------------------------------------------------------------
def test_noise_models():
    assert build_noise_model(NoiseSpec()) is None
    assert build_noise_model(NoiseSpec("depolarizing", 0.0)) is None
    for m in ("depolarizing", "amplitude_damping", "phase_damping", "readout", "combined"):
        assert build_noise_model(NoiseSpec(m, 0.05)) is not None


def test_idle_relaxation_replaces_delay(ideal):
    qc = QuantumCircuit(1, 1)
    qc.x(0); qc.delay(50.0, 0, unit="us"); qc.measure(0, 0)
    out = apply_idle_relaxation(qc, 50.0, 30.0)
    assert "delay" not in out.count_ops()
    res = ideal.run([qc], 20000, seed=2, idle_relaxation=(50.0, 30.0)).counts[0]
    assert res["1"] / 20000 == pytest.approx(math.exp(-1), abs=0.015)
    with pytest.raises(ConfigError):
        apply_idle_relaxation(qc, 10.0, 30.0)
