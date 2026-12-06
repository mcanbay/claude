import math

import numpy as np
import pytest
from qiskit.quantum_info import DensityMatrix, Statevector

from qlab.backends import AerSimulatorBackend
from qlab.config import BasisSpec, ConfigError, NoiseSpec, StateSpec
from qlab.experiments import EXPERIMENTS, get_experiment
from qlab.experiments.bell import mermin_lhv_bound, mermin_terms
from qlab.experiments.decoherence import evolve_state, single_qubit_kraus
from qlab.experiments.zeno import final_p0_theory, survival_theory


def cases():
    for eid, exp in EXPERIMENTS.items():
        for n in sorted({exp.min_qubits, 3}):
            yield eid, n


@pytest.mark.parametrize("eid,n", list(cases()))
def test_every_experiment_runs_and_has_all_sections(ideal, eid, n):
    exp = get_experiment(eid)
    cfg = exp.default_config(n)
    cfg.shots = 2048
    res = exp.run(cfg, ideal)
    an = res.analysis
    assert res.mathematics.strip() and res.hypothesis_text.strip()
    assert an.summary and an.inferences and an.metrics
    assert an.hypothesis is not None
    assert an.hypothesis.supported is True, an.hypothesis.evidence
    for r in res.records:
        assert sum(r.counts.values()) == r.shots
    assert res.snapshots


@pytest.mark.parametrize("eid", list(EXPERIMENTS))
def test_experiments_support_ten_qubits_build(eid):
    exp = get_experiment(eid)
    cfg = exp.default_config(10)
    if eid == "zeno":
        cfg.params["n_measurements"] = 5
    exp.validate(cfg)
    specs = exp.build(cfg)
    assert all(s.circuit.num_qubits == 10 for s in specs)


def test_seed_reproducibility(ideal):
    exp = get_experiment("pure_vs_mixed")
    cfg = exp.default_config(2)
    a, b = exp.run(cfg, ideal), exp.run(cfg, ideal)
    assert [r.counts for r in a.records] == [r.counts for r in b.records]
    cfg.seed = 99
    c = exp.run(cfg, ideal)
    assert [r.counts for r in a.records] != [r.counts for r in c.records]


def test_unknown_param_and_bad_qubits():
    exp = get_experiment("bell")
    cfg = exp.default_config(2)
    cfg.params["yok"] = 1
    with pytest.raises(ConfigError):
        exp.validate(cfg)
    with pytest.raises(ConfigError):
        exp.validate(exp.default_config(1))
    z = get_experiment("zeno")
    cfg = z.default_config(2)
    cfg.params.update(mode="ancilla", n_measurements=5)
    with pytest.raises(ConfigError):
        z.validate(cfg)
    d = get_experiment("decoherence")
    cfg = d.default_config(1)
    cfg.params.update(t1=10, t2=30)
    with pytest.raises(ConfigError):
        d.validate(cfg)


# --- fiziksel doğruluk denetimleri --------------------------------------
def test_interference_which_path_visibility(ideal):
    exp = get_experiment("interference")
    cfg = exp.default_config(2)
    cfg.params.update(which_path=True, marker_strength=math.pi / 2)
    cfg.shots = 8192
    res = exp.run(cfg, ideal)
    assert res.metrics["görünürlük V (teori)"] == pytest.approx(math.cos(math.pi / 4), abs=1e-6)
    assert res.metrics["görünürlük V (deney)"] == pytest.approx(math.cos(math.pi / 4), abs=0.05)
    assert res.metrics["D² + V²_deney"] <= 1.05


def test_chsh_value_and_product_state_no_violation(ideal):
    exp = get_experiment("bell")
    cfg = exp.default_config(2)
    cfg.shots = 8192
    res = exp.run(cfg, ideal)
    assert res.metrics["S (CHSH) — teori"] == pytest.approx(2 * math.sqrt(2), abs=1e-9)
    assert abs(res.metrics["S (CHSH) — deney"] - 2 * math.sqrt(2)) < 0.1
    cfg.state = StateSpec("product", math.pi / 2, 0.0)
    res2 = exp.run(cfg, ideal)
    assert abs(res2.metrics["S (CHSH) — teori"]) <= 2 + 1e-9
    assert res2.analysis.hypothesis.supported is False


@pytest.mark.parametrize("n", [3, 4, 5])
def test_mermin(ideal, n):
    assert len(mermin_terms(n)) == 2 ** (n - 1)
    exp = get_experiment("bell")
    res = exp.run(exp.default_config(n), ideal)
    key = f"⟨M_{n}⟩ (Mermin) — teori"
    assert res.metrics[key] == pytest.approx(2 ** (n - 1))
    assert res.metrics["yerel gizli değişken sınırı"] == mermin_lhv_bound(n)


def test_bell_noise_reduces_violation():
    exp = get_experiment("bell")
    cfg = exp.default_config(2)
    cfg.shots = 4096
    strong = exp.run(cfg, AerSimulatorBackend(NoiseSpec("depolarizing", 0.2)))
    assert strong.metrics["S (CHSH) — deney"] < 2.5


def test_pure_vs_mixed_z_basis_not_testable(ideal):
    exp = get_experiment("pure_vs_mixed")
    cfg = exp.default_config(1)
    cfg.basis = BasisSpec("Z")
    assert exp.run(cfg, ideal).analysis.hypothesis.supported is None


def test_pure_vs_mixed_theory_values(ideal):
    exp = get_experiment("pure_vs_mixed")
    res = exp.run(exp.default_config(1), ideal)
    assert res.metrics["saflık Tr(ρ²) — karışım"] == pytest.approx(0.5)
    assert res.metrics["TVD(saf, karışım) | X — teori"] == pytest.approx(0.5)
    assert res.metrics["TVD(saf, karışım) | Z — teori"] == pytest.approx(0.0)


def test_superposition_rejects_wrong_model_under_strong_readout_noise():
    exp = get_experiment("superposition")
    cfg = exp.default_config(1)
    cfg.state = StateSpec("product", theta=0.0)  # |0⟩
    cfg.basis = BasisSpec("Z")
    cfg.shots = 4096
    res = exp.run(cfg, AerSimulatorBackend(NoiseSpec("readout", 0.2)))
    assert res.analysis.hypothesis.supported is False


def test_superposition_sparse_ten_qubits(ideal):
    exp = get_experiment("superposition")
    res = exp.run(exp.default_config(10), ideal)
    assert res.metrics["uyum testi yöntemi"].startswith("qubit marjinalleri")
    assert res.analysis.hypothesis.supported is True


def test_entanglement_product_state_not_entangled(ideal):
    exp = get_experiment("entanglement")
    cfg = exp.default_config(2)
    cfg.state = StateSpec("product", math.pi / 2, 0.0)
    res = exp.run(cfg, ideal)
    assert res.analysis.hypothesis.supported is False
    assert res.metrics["[kuramsal] concurrence"] == pytest.approx(0, abs=1e-6)


def test_entanglement_bell_psi_detected_by_pair_witness(ideal):
    exp = get_experiment("entanglement")
    cfg = exp.default_config(2)
    cfg.state = StateSpec("bell", bell_variant="psi-")
    res = exp.run(cfg, ideal)
    assert res.metrics["Σ (teori)"] == pytest.approx(3)
    assert res.analysis.hypothesis.supported is True


def test_decoherence_channel_analytic():
    t1, t2, t = 50.0, 30.0, 20.0
    rho0 = DensityMatrix(Statevector(np.array([1, 1]) / math.sqrt(2)))
    rho = evolve_state(rho0, t1, t2, t).data
    assert abs(rho[0, 1]) == pytest.approx(0.5 * math.exp(-t / t2), rel=1e-5)
    assert rho[1, 1].real == pytest.approx(0.5 * math.exp(-t / t1), rel=1e-5)
    # GHZ koherensı e^{-n t/T2}
    n = 3
    ghz = np.zeros(8); ghz[0] = ghz[7] = 1 / math.sqrt(2)
    r3 = evolve_state(DensityMatrix(Statevector(ghz)), t1, t2, t).data
    assert abs(r3[0, 7]) == pytest.approx(0.5 * math.exp(-n * t / t2), rel=1e-5)
    assert len(single_qubit_kraus(t1, t2, 0).data) == 1


def test_decoherence_experiment_matches_lindblad(ideal):
    exp = get_experiment("decoherence")
    cfg = exp.default_config(1)
    cfg.shots = 8192
    res = exp.run(cfg, ideal)
    # |+⟩ için Loschmidt sadakati F(t) = ½(1 + e^{-t/T2}) + popülasyon katkısı ≈ teori
    assert res.metrics["RMSE(F_deney, F_teori)"] < 0.02
    assert res.backend["run_options"]["idle_relaxation"] == [50.0, 30.0]


def test_zeno_theory_and_limit(ideal):
    assert survival_theory(math.pi, 1) == pytest.approx(0, abs=1e-12)
    assert survival_theory(math.pi, 1000) > 0.997
    assert final_p0_theory(math.pi, 1) == pytest.approx(0, abs=1e-12)
    for mode, n in (("mid_circuit", 1), ("ancilla", 5)):
        exp = get_experiment("zeno")
        cfg = exp.default_config(n)
        cfg.shots = 4096
        cfg.params.update(mode=mode, n_measurements=5)
        res = exp.run(cfg, ideal)
        assert res.metrics["P_Nmaks (teori)"] == pytest.approx(survival_theory(math.pi, 5))
        assert res.metrics["P_Nmaks (deney)"] == pytest.approx(survival_theory(math.pi, 5), abs=0.04)


@pytest.mark.parametrize("mode", ["quantum", "classical"])
def test_delayed_choice_timing_independent(ideal, mode):
    exp = get_experiment("delayed_choice")
    cfg = exp.default_config(2)
    cfg.params["mode"] = mode
    cfg.shots = 4096
    res = exp.run(cfg, ideal)
    for r in res.records[1:]:
        if r.meta["order"] == "önce":
            other = res.record(r.label.replace("önce", "sonra"))
            assert r.theory == pytest.approx(other.theory)
    assert res.metrics["V dalga (teori)"] == pytest.approx(1, abs=1e-6)
    assert res.metrics["V parçacık (teori)"] == pytest.approx(0, abs=1e-6)
    assert res.metrics["V marjinal (teori) = sin²(α/2)"] == pytest.approx(0.5, abs=1e-6)
    assert res.analysis.hypothesis.supported is True


@pytest.mark.parametrize("n,kind,phi", [(2, "ghz", 0.0), (3, "ghz", 1.0), (4, "ghz", math.pi), (3, "product", 0.0), (3, "w", 0.0)])
def test_ghz_fidelity_witness_equals_true_fidelity(ideal, n, kind, phi):
    from qlab.analysis import ghz_fidelity
    from qlab.states import target_statevector

    exp = get_experiment("entanglement")
    cfg = exp.default_config(n)
    cfg.state = StateSpec(kind, math.pi / 2, phi)
    res = exp.run(cfg, ideal)
    true_f = ghz_fidelity(target_statevector(cfg.state, n), math.pi / 2, phi if kind == "ghz" else 0.0)
    assert res.metrics["F_GHZ (teori)"] == pytest.approx(true_f, abs=1e-9)
