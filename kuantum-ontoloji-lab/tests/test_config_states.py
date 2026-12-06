import math

import numpy as np
import pytest

from qlab.config import BasisSpec, ConfigError, ExperimentConfig, NoiseSpec, StateSpec
from qlab.states import dirac_notation, parse_amplitudes, preparation_circuit, target_statevector, theta_from_p0, w_state_vector


def test_config_roundtrip_and_fingerprint():
    cfg = ExperimentConfig("bell", n_qubits=2, shots=2048, seed=7, state=StateSpec("ghz"), basis=BasisSpec("X"),
                           noise=NoiseSpec("depolarizing", 0.01), params={"a": 0.1})
    back = ExperimentConfig.from_json(cfg.to_json())
    assert back == cfg
    assert back.fingerprint() == cfg.fingerprint()
    cfg2 = ExperimentConfig.from_dict({**cfg.to_dict(), "seed": 8})
    assert cfg2.fingerprint() != cfg.fingerprint()


@pytest.mark.parametrize("kw", [
    {"n_qubits": 0}, {"n_qubits": 11}, {"shots": 0}, {"seed": -1},
    {"state": StateSpec(theta=4.0)}, {"basis": BasisSpec("W")}, {"noise": NoiseSpec("depolarizing", 1.5)},
    {"state": StateSpec("bell")},  # n=1
    {"state": StateSpec("basis", bitstring="012")},
])
def test_config_validation_errors(kw):
    cfg = ExperimentConfig("superposition", **kw)
    with pytest.raises(ConfigError):
        cfg.validate()


def test_parse_amplitudes_formats():
    v = parse_amplitudes("1, 1j; 0.5+0.5i\n1@180", 2)
    raw = np.array([1, 1j, 0.5 + 0.5j, -1])
    np.testing.assert_allclose(v, raw / np.linalg.norm(raw), atol=1e-12)
    with pytest.raises(ConfigError):
        parse_amplitudes("1, 0, 0", 2)
    with pytest.raises(ConfigError):
        parse_amplitudes("0, 0", 1)
    with pytest.raises(ConfigError):
        parse_amplitudes("abc, 1", 1)


def test_product_state_amplitudes_and_phase():
    st = StateSpec("product", theta=theta_from_p0(0.3), phi=math.pi / 3)
    sv = target_statevector(st, 1).data
    assert abs(abs(sv[0]) ** 2 - 0.3) < 1e-12
    assert abs(np.angle(sv[1] / sv[0]) - math.pi / 3) < 1e-12
    sv2 = target_statevector(st, 3).data
    np.testing.assert_allclose(sv2, np.kron(np.kron(sv, sv), sv), atol=1e-12)


def test_ghz_bell_w_basis_custom():
    sv = target_statevector(StateSpec("ghz", theta=math.pi / 2, phi=math.pi), 3).data
    expect = np.zeros(8, complex); expect[0] = 1 / math.sqrt(2); expect[7] = -1 / math.sqrt(2)
    np.testing.assert_allclose(sv, expect, atol=1e-12)
    for var, idx, sign in (("phi+", (0, 3), 1), ("phi-", (0, 3), -1), ("psi+", (1, 2), 1), ("psi-", (1, 2), -1)):
        v = target_statevector(StateSpec("bell", bell_variant=var), 2).data
        assert abs(abs(v[idx[0]]) - 1 / math.sqrt(2)) < 1e-12 and abs(abs(v[idx[1]]) - 1 / math.sqrt(2)) < 1e-12
        assert abs(v[idx[1]] / v[idx[0]] - sign) < 1e-9
    w = target_statevector(StateSpec("w"), 4).data
    assert abs(abs(np.vdot(w, w_state_vector(4))) - 1) < 1e-9
    b = target_statevector(StateSpec("basis", bitstring="101"), 3).data
    assert abs(b[5]) == pytest.approx(1)
    c = target_statevector(StateSpec("custom", amplitudes="0, 1, 1j, 0"), 2).data
    assert abs(c[1]) == pytest.approx(1 / math.sqrt(2)) and abs(c[2]) == pytest.approx(1 / math.sqrt(2))
    assert "|01⟩" in dirac_notation(c, 2)


def test_preparation_is_invertible():
    qc = preparation_circuit(StateSpec("custom", amplitudes="1,2,3,4,5,6,7,8"), 3)
    from qiskit.quantum_info import Statevector
    back = Statevector(qc.compose(qc.inverse())).data
    assert abs(back[0]) == pytest.approx(1, abs=1e-9)
