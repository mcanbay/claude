import importlib.util
from types import SimpleNamespace

import pytest
from qiskit import QuantumCircuit

from qlab.backends import ExternalCountsBackend, available_backends, create_backend, register_backend
from qlab.backends.base import BackendRunResult, QuantumBackend
from qlab.config import NoiseSpec


def bell_circuit(name="bell"):
    qc = QuantumCircuit(2, 2, name=name)
    qc.h(0); qc.cx(0, 1); qc.measure([0, 1], [0, 1])
    return qc


def test_aer_reproducible_and_shot_groups(ideal):
    c = [bell_circuit("a"), bell_circuit("b")]
    r1 = ideal.run(c, [100, 300], seed=5)
    r2 = ideal.run(c, [100, 300], seed=5)
    assert r1.counts == r2.counts
    assert sum(r1.counts[0].values()) == 100 and sum(r1.counts[1].values()) == 300
    assert set(r1.counts[0]) <= {"00", "11"}


def test_noisy_density_matrix(noisy, ideal):
    qc = QuantumCircuit(2); qc.h(0); qc.cx(0, 1)
    dm = noisy.density_matrix(qc)
    assert dm.shape == (4, 4)
    assert abs(dm[0, 3]) < 0.5  # gürültü koherensı azaltır
    assert abs(ideal.density_matrix(qc)[0, 3]) == pytest.approx(0.5)


def test_external_backend():
    be = ExternalCountsBackend({"bell": {"00": 10, "11": 6}})
    assert be.run([bell_circuit()], 16).counts == [{"00": 10, "11": 6}]
    with pytest.raises(KeyError):
        be.run([bell_circuit("baska")], 16)


def test_registry_and_plugin():
    keys = {e.key for e in available_backends()}
    assert {"aer", "aer_ideal", "external"} <= keys
    be = create_backend("aer", noise=NoiseSpec("readout", 0.1))
    assert be.noise_model is not None

    class Dummy(QuantumBackend):
        name = "dummy"

        def _run_batch(self, circuits, shots, seed, **o):
            return BackendRunResult([{"0" * c.num_clbits: shots} for c in circuits], self.name, False)

    register_backend("dummy", "Sahte test", lambda **_: Dummy())
    assert create_backend("dummy").run([bell_circuit()], 7).counts == [{"00": 7}]
    with pytest.raises(KeyError):
        create_backend("yok_boyle")


def test_capacity_check():
    class Small(QuantumBackend):
        name, max_qubits = "small", 1

        def _run_batch(self, *a, **k):  # pragma: no cover
            raise AssertionError

    with pytest.raises(ValueError):
        Small().run([bell_circuit()], 10)


@pytest.mark.skipif(importlib.util.find_spec("qiskit_ibm_runtime") is None, reason="qiskit-ibm-runtime yok")
def test_fake_hardware_backend():
    be = create_backend("fake", fake_name="FakeManilaV2")
    r = be.run([bell_circuit()], 2000, seed=3)
    c = r.counts[0]
    assert sum(c.values()) == 2000
    assert (c.get("00", 0) + c.get("11", 0)) / 2000 > 0.8  # gerçekçi gürültü, ama Bell korelasyonu korunur
    assert r.counts == be.run([bell_circuit()], 2000, seed=3).counts


@pytest.mark.skipif(importlib.util.find_spec("qiskit_ibm_runtime") is None, reason="qiskit-ibm-runtime yok")
def test_ibm_backend_with_mocked_service(monkeypatch):
    """Gerçek ağ bağlantısı olmadan IBM arka ucunun sarmalayıcı mantığı."""
    from qiskit_ibm_runtime.fake_provider import FakeManilaV2

    import qlab.backends.ibm as ibm_mod

    fake = FakeManilaV2()

    class FakeSampler:
        def __init__(self, mode):
            self.mode = mode

        def run(self, pubs, shots):
            counts = [mode_run(c, shots) for c in pubs]
            result = [SimpleNamespace(join_data=lambda c=c: SimpleNamespace(get_counts=lambda: c)) for c in counts]
            return SimpleNamespace(job_id=lambda: "job-123", result=lambda: result)

    def mode_run(c, shots):
        return fake.run(c, shots=shots, seed_simulator=1).result().get_counts()

    import qiskit_ibm_runtime
    monkeypatch.setattr(qiskit_ibm_runtime, "SamplerV2", FakeSampler)
    service = SimpleNamespace(backend=lambda name: fake, least_busy=lambda **k: fake)
    be = ibm_mod.IBMQuantumBackend(service=service)
    r = be.run([bell_circuit()], 1000)
    assert r.is_hardware and r.job_ids == ["job-123"]
    assert sum(r.counts[0].values()) == 1000
