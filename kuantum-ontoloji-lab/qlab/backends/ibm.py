"""IBM Quantum gerçek donanım arka ucu (qiskit-ibm-runtime SamplerV2).

Kimlik bilgisi sırası: açık `token` argümanı → QISKIT_IBM_TOKEN ortam değişkeni →
`QiskitRuntimeService.save_account` ile kaydedilmiş hesap. Token asla dışa aktarılan
deney dosyalarına yazılmaz.
"""

from __future__ import annotations

import os
from typing import Any

from qiskit.transpiler import generate_preset_pass_manager

from .base import BackendRunResult, QuantumBackend


class IBMQuantumBackend(QuantumBackend):
    is_hardware = True

    def __init__(
        self,
        backend_name: str | None = None,
        token: str | None = None,
        instance: str | None = None,
        channel: str = "ibm_quantum_platform",
        optimization_level: int = 1,
        service: Any = None,
    ):
        try:
            from qiskit_ibm_runtime import QiskitRuntimeService
        except ImportError as exc:  # pragma: no cover
            raise ImportError("Gerçek donanım için: pip install qiskit-ibm-runtime") from exc
        if service is None:
            token = token or os.environ.get("QISKIT_IBM_TOKEN")
            kwargs: dict[str, Any] = {"channel": channel}
            if token:
                kwargs["token"] = token
            if instance:
                kwargs["instance"] = instance
            service = QiskitRuntimeService(**kwargs)
        self.service = service
        self.backend = (
            service.backend(backend_name) if backend_name else service.least_busy(operational=True, simulator=False)
        )
        self.name = f"ibm:{self.backend.name}"
        self.max_qubits = getattr(self.backend, "num_qubits", None)
        self.optimization_level = optimization_level

    def _run_batch(self, circuits, shots, seed, **options) -> BackendRunResult:
        from qiskit_ibm_runtime import SamplerV2

        pm = generate_preset_pass_manager(optimization_level=self.optimization_level, backend=self.backend)
        isa = list(pm.run(circuits))
        sampler = SamplerV2(mode=self.backend)
        job = sampler.run(isa, shots=shots)
        result = job.result()
        counts = [dict(pub.join_data().get_counts()) for pub in result]
        return BackendRunResult(
            counts=counts,
            backend_name=self.name,
            is_hardware=True,
            job_ids=[job.job_id()],
            metadata={"transpiled_depths": [c.depth() for c in isa]},
        )

    def describe(self) -> dict[str, Any]:
        d = super().describe()
        d.update({"provider": "IBM Quantum (qiskit-ibm-runtime SamplerV2)", "device": self.backend.name})
        return d
