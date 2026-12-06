"""Herhangi bir Qiskit BackendV2 nesnesini (sahte veya gerçek) saran bağdaştırıcı.

Örnekler: qiskit_ibm_runtime.fake_provider sahte donanımları, IonQ / AWS Braket /
IQM sağlayıcılarının Qiskit arka uçları. Devreler hedef donanımın yerel kapı
kümesine ve bağlantı haritasına göre derlenir (transpile).
"""

from __future__ import annotations

from typing import Any

from qiskit import QuantumCircuit
from qiskit.transpiler import generate_preset_pass_manager

from .base import BackendRunResult, QuantumBackend


class QiskitBackendAdapter(QuantumBackend):
    def __init__(self, backend, name: str | None = None, is_hardware: bool = True, optimization_level: int = 1):
        self.backend = backend
        self.name = name or getattr(backend, "name", "qiskit_backend")
        self.is_hardware = is_hardware
        self.optimization_level = optimization_level
        self.max_qubits = getattr(backend, "num_qubits", None)

    def _isa(self, circuits: list[QuantumCircuit], seed: int | None) -> list[QuantumCircuit]:
        pm = generate_preset_pass_manager(
            optimization_level=self.optimization_level,
            backend=self.backend,
            seed_transpiler=seed if seed is not None else 0,
        )
        return list(pm.run(circuits))

    def _run_batch(self, circuits, shots, seed, **options) -> BackendRunResult:
        isa = self._isa(circuits, seed)
        run_kw: dict[str, Any] = {"shots": shots}
        if seed is not None:
            run_kw["seed_simulator"] = seed  # sahte arka uçlar (Aer) için; gerçekte yok sayılır
        try:
            job = self.backend.run(isa, **run_kw)
        except TypeError:
            run_kw.pop("seed_simulator", None)
            job = self.backend.run(isa, **run_kw)
        result = job.result()
        counts = [dict(result.get_counts(i)) for i in range(len(isa))]
        job_id = getattr(job, "job_id", lambda: "")()
        depth = [c.depth() for c in isa]
        return BackendRunResult(
            counts=counts,
            backend_name=self.name,
            is_hardware=self.is_hardware,
            job_ids=[job_id] if job_id else [],
            metadata={"transpiled_depths": depth},
        )

    def describe(self) -> dict[str, Any]:
        d = super().describe()
        d.update({"provider_backend": str(getattr(self.backend, "name", self.backend)), "optimization_level": self.optimization_level})
        return d


def fake_backend_names() -> list[str]:
    """Kurulu ise qiskit-ibm-runtime sahte (gürültü profilli) donanımlarının adları."""
    try:
        from qiskit_ibm_runtime import fake_provider
    except Exception:  # pragma: no cover - isteğe bağlı bağımlılık
        return []
    names = []
    for attr in dir(fake_provider):
        if attr.startswith("Fake") and attr.endswith("V2") and attr != "FakeProviderForBackendV2":
            names.append(attr)
    return sorted(names)


def make_fake_backend(class_name: str = "FakeManilaV2") -> QiskitBackendAdapter:
    from qiskit_ibm_runtime import fake_provider

    backend = getattr(fake_provider, class_name)()
    adapter = QiskitBackendAdapter(backend, name=f"fake:{backend.name}", is_hardware=False)
    adapter.supports_mid_circuit_measurement = True
    return adapter
