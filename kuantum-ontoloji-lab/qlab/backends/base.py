"""Kuantum arka uç (backend) soyutlaması.

Her arka uç aynı arayüzü sunar: devre listesi + ölçüm sayısı → sayım listesi.
Böylece aynı deney, değiştirilmeden simülatörde ya da gerçek donanımda koşar.
Yeni bir sağlayıcı eklemek için `QuantumBackend` alt sınıfı yazıp
`qlab.backends.registry.register_backend` ile kaydetmek yeterlidir.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from qiskit import QuantumCircuit


@dataclass
class BackendRunResult:
    counts: list[dict[str, int]]
    backend_name: str
    is_hardware: bool
    job_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class QuantumBackend(ABC):
    """Tüm arka uçların ortak arayüzü."""

    name: str = "soyut"
    is_hardware: bool = False
    supports_mid_circuit_measurement: bool = True
    max_qubits: int | None = None

    def run(
        self,
        circuits: Sequence[QuantumCircuit],
        shots: int | Sequence[int],
        seed: int | None = None,
        **options: Any,
    ) -> BackendRunResult:
        """Devreleri çalıştırır. `shots` devre başına farklı olabilir.

        Aynı ölçüm sayısına sahip devreler tek bir iş (job) olarak gönderilir.
        """
        circuits = list(circuits)
        shot_list = [int(shots)] * len(circuits) if isinstance(shots, (int, np.integer)) else [int(s) for s in shots]
        if len(shot_list) != len(circuits):
            raise ValueError("Ölçüm sayısı listesi devre sayısıyla eşleşmiyor.")
        self.check_capacity(circuits)
        groups: dict[int, list[int]] = {}
        for i, s in enumerate(shot_list):
            groups.setdefault(s, []).append(i)
        counts: list[dict[str, int] | None] = [None] * len(circuits)
        job_ids: list[str] = []
        meta: dict[str, Any] = {}
        for g, (s, idx) in enumerate(sorted(groups.items())):
            sub_seed = None if seed is None else seed + 7919 * g
            res = self._run_batch([circuits[i] for i in idx], s, sub_seed, **options)
            for i, c in zip(idx, res.counts):
                counts[i] = {k.replace(" ", ""): int(v) for k, v in c.items()}
            job_ids.extend(res.job_ids)
            meta.update(res.metadata)
        return BackendRunResult(
            counts=[c or {} for c in counts],
            backend_name=self.name,
            is_hardware=self.is_hardware,
            job_ids=job_ids,
            metadata=meta,
        )

    def check_capacity(self, circuits: Sequence[QuantumCircuit]) -> None:
        if self.max_qubits is not None:
            for c in circuits:
                if c.num_qubits > self.max_qubits:
                    raise ValueError(f"{self.name} en fazla {self.max_qubits} qubit destekler ({c.num_qubits} istendi).")

    @abstractmethod
    def _run_batch(self, circuits: list[QuantumCircuit], shots: int, seed: int | None, **options: Any) -> BackendRunResult:
        """Aynı ölçüm sayılı devre grubunu çalıştırır."""

    def density_matrix(self, circuit: QuantumCircuit, **options: Any) -> np.ndarray | None:
        """Ölçümsüz devrenin (gürültülü) yoğunluk matrisi; desteklenmiyorsa None."""
        return None

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "is_hardware": self.is_hardware,
            "max_qubits": self.max_qubits,
            "supports_mid_circuit_measurement": self.supports_mid_circuit_measurement,
        }
