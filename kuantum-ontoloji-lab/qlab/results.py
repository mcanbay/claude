"""Deney sonuç veri yapıları. Felsefi yorum alanı BİLİNÇLİ OLARAK yoktur:
fiziksel sonuçlar ile felsefi notlar ayrı modüllerde ve ayrı dosyalarda tutulur."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

from .config import ExperimentConfig


@dataclass
class CircuitRecord:
    """Arka uçta koşturulan tek bir devre ve sonucu."""

    label: str
    circuit: QuantumCircuit | None
    counts: dict[str, int]
    theory: dict[str, float] | None = None
    shots: int = 0
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Distribution:
    """Histogramda gösterilecek (gerekirse birden çok devreden birleştirilmiş) dağılım."""

    label: str
    counts: dict[str, int]
    theory: dict[str, float] | None = None


@dataclass
class Series:
    """Çizgi grafiği verisi (ör. faz taraması). Aynı `group` aynı grafiği paylaşır."""

    name: str
    x: list[float]
    y: list[float] | None = None
    y_theory: list[float] | None = None
    y_err: list[float] | None = None
    x_label: str = "x"
    y_label: str = "y"
    group: str = ""


@dataclass
class StateSnapshot:
    label: str
    density_matrix: np.ndarray
    statevector: np.ndarray | None = None
    noisy: bool = False

    @property
    def n_qubits(self) -> int:
        return int(round(np.log2(self.density_matrix.shape[0])))


@dataclass
class HypothesisOutcome:
    statement: str
    criterion: str
    supported: bool | None = None  # None: bu yapılandırmada test edilemez
    evidence: str = ""

    @property
    def verdict(self) -> str:
        return {True: "DESTEKLENDİ", False: "DESTEKLENMEDİ", None: "TEST EDİLEMEDİ"}[self.supported]


@dataclass
class Analysis:
    """Bir deneyin `analyze` çıktısı."""

    metrics: dict[str, Any] = field(default_factory=dict)
    distributions: list[Distribution] = field(default_factory=list)
    series: list[Series] = field(default_factory=list)
    tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    hypothesis: HypothesisOutcome | None = None
    summary: str = ""
    inferences: list[str] = field(default_factory=list)
    bloch: dict[str, list[tuple[float, float, float]]] = field(default_factory=dict)
    trajectories: dict[str, list[tuple[float, float, float]]] = field(default_factory=dict)


@dataclass
class ExperimentResult:
    experiment_id: str
    title: str
    config: ExperimentConfig
    backend: dict[str, Any]
    records: list[CircuitRecord]
    analysis: Analysis
    mathematics: str
    hypothesis_text: str
    snapshots: list[StateSnapshot] = field(default_factory=list)
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    duration_s: float = 0.0
    warnings: list[str] = field(default_factory=list)

    @property
    def metrics(self) -> dict[str, Any]:
        return self.analysis.metrics

    def record(self, label: str) -> CircuitRecord:
        for r in self.records:
            if r.label == label:
                return r
        raise KeyError(label)
