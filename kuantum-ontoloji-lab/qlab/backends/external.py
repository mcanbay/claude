"""Harici sonuç arka ucu: başka bir ortamda (ör. bulut konsolu) gerçek donanımda
koşturulmuş devrelerin sayımlarını, devre etiketine göre deney analizine besler.

Beklenen JSON biçimi: {"<devre adı>": {"00": 512, "11": 488}, ...}
Devre adları, dışa aktarılan QASM dosyalarındaki adlarla aynıdır.
"""

from __future__ import annotations

from collections.abc import Mapping

from .base import BackendRunResult, QuantumBackend


class ExternalCountsBackend(QuantumBackend):
    def __init__(self, counts_by_name: Mapping[str, Mapping[str, int]], name: str = "harici_donanım", is_hardware: bool = True):
        self.counts_by_name = {k: dict(v) for k, v in counts_by_name.items()}
        self.name = name
        self.is_hardware = is_hardware

    def _run_batch(self, circuits, shots, seed, **options) -> BackendRunResult:
        out = []
        for c in circuits:
            if c.name not in self.counts_by_name:
                raise KeyError(f"Harici sonuçlarda '{c.name}' devresi bulunamadı.")
            out.append(self.counts_by_name[c.name])
        return BackendRunResult(counts=out, backend_name=self.name, is_hardware=self.is_hardware)
