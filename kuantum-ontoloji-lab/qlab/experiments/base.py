"""Deney temel sınıfı ve parametre şeması."""

from __future__ import annotations

import math
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from typing import Any, ClassVar

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from ..backends.base import QuantumBackend
from ..config import ConfigError, ExperimentConfig, StateSpec
from ..exact import BranchLimitError, ideal_distribution
from ..results import Analysis, CircuitRecord, ExperimentResult, StateSnapshot


@dataclass(frozen=True)
class ParamSpec:
    """Deneye özgü parametre tanımı (arayüz otomatik üretilir, değerler doğrulanır).

    kind: 'float' | 'int' | 'angle' (radyan saklanır, derece gösterilir) | 'bool' | 'choice'
    """

    name: str
    label: str
    kind: str
    default: Any
    min: float | None = None
    max: float | None = None
    step: float | None = None
    choices: tuple = ()
    choice_labels: tuple = ()
    help: str = ""

    def coerce(self, value: Any) -> Any:
        if value is None:
            value = self.default
        if self.kind == "bool":
            return bool(value)
        if self.kind == "choice":
            if value not in self.choices:
                raise ConfigError(f"{self.label}: geçersiz seçim {value!r}")
            return value
        num = float(value)
        if self.kind == "int":
            num = int(round(num))
        if not math.isfinite(num):
            raise ConfigError(f"{self.label}: sonlu bir sayı olmalıdır.")
        if self.min is not None and num < self.min - 1e-12:
            raise ConfigError(f"{self.label}: en az {self.min} olmalıdır.")
        if self.max is not None and num > self.max + 1e-12:
            raise ConfigError(f"{self.label}: en çok {self.max} olmalıdır.")
        return num


@dataclass
class CircuitSpec:
    label: str
    circuit: QuantumCircuit
    shots: int | None = None
    theory: dict[str, float] | None = None
    compute_theory: bool = True
    meta: dict[str, Any] = field(default_factory=dict)


class Experiment(ABC):
    id: ClassVar[str]
    title: ClassVar[str]
    summary: ClassVar[str] = ""
    min_qubits: ClassVar[int] = 1
    max_qubits: ClassVar[int] = 10
    default_qubits: ClassVar[int] = 1
    uses_state: ClassVar[bool] = False
    uses_basis: ClassVar[bool] = False
    default_state: ClassVar[StateSpec | None] = None
    default_basis: ClassVar[str] = "Z"
    params: ClassVar[tuple[ParamSpec, ...]] = ()

    # ------------------------------------------------------------------
    def default_config(self, n_qubits: int | None = None, **overrides: Any) -> ExperimentConfig:
        from ..config import BasisSpec

        n = n_qubits if n_qubits is not None else max(self.min_qubits, self.default_qubits)
        cfg = ExperimentConfig(
            experiment_id=self.id,
            n_qubits=n,
            state=replace(self.default_state) if self.default_state else StateSpec(),
            basis=BasisSpec(name=self.default_basis),
            params={p.name: p.default for p in self.params},
        )
        for k, v in overrides.items():
            setattr(cfg, k, v)
        return cfg

    def p(self, cfg: ExperimentConfig) -> dict[str, Any]:
        """Doğrulanmış deney parametreleri (eksikler varsayılanla doldurulur)."""
        unknown = set(cfg.params) - {s.name for s in self.params}
        if unknown:
            raise ConfigError(f"Bilinmeyen parametre(ler): {sorted(unknown)}")
        return {s.name: s.coerce(cfg.params.get(s.name)) for s in self.params}

    def validate(self, cfg: ExperimentConfig) -> None:
        if cfg.experiment_id != self.id:
            raise ConfigError(f"Yapılandırma '{cfg.experiment_id}' deneyine ait, '{self.id}' değil.")
        cfg.validate()
        if not (self.min_qubits <= cfg.n_qubits <= self.max_qubits):
            raise ConfigError(f"{self.title}: qubit sayısı {self.min_qubits}–{self.max_qubits} olmalıdır.")
        self.p(cfg)
        self.extra_validate(cfg)

    def extra_validate(self, cfg: ExperimentConfig) -> None:
        """Alt sınıflar deneye özgü kısıtları burada denetler."""

    # --- alt sınıfların uygulayacağı yöntemler -------------------------
    @abstractmethod
    def build(self, cfg: ExperimentConfig) -> list[CircuitSpec]: ...

    @abstractmethod
    def analyze(self, cfg: ExperimentConfig, records: list[CircuitRecord]) -> Analysis: ...

    @abstractmethod
    def mathematics(self, cfg: ExperimentConfig) -> str: ...

    @abstractmethod
    def hypothesis(self, cfg: ExperimentConfig) -> str: ...

    def run_options(self, cfg: ExperimentConfig) -> dict[str, Any]:
        return {}

    def representative_circuit(self, cfg: ExperimentConfig) -> QuantumCircuit | None:
        """Ölçüm öncesi durumu temsil eden (ölçümsüz) devre."""
        return None

    def snapshots(self, cfg: ExperimentConfig, backend: QuantumBackend | None) -> list[StateSnapshot]:
        rep = self.representative_circuit(cfg)
        if rep is None:
            return []
        sv = Statevector(rep)
        out = [StateSnapshot("ideal", np.outer(sv.data, sv.data.conj()), sv.data.copy())]
        if backend is not None and not backend.is_hardware:
            try:
                dm = backend.density_matrix(rep, **self.run_options(cfg))
            except Exception:
                dm = None
            if dm is not None and not np.allclose(dm, out[0].density_matrix, atol=1e-9):
                out.append(StateSnapshot(f"gürültülü ({backend.name})", dm, None, noisy=True))
        return out

    # ------------------------------------------------------------------
    def run(self, cfg: ExperimentConfig, backend: QuantumBackend) -> ExperimentResult:
        t0 = time.perf_counter()
        self.validate(cfg)
        specs = self.build(cfg)
        names = [s.label for s in specs]
        if len(set(names)) != len(names):
            raise RuntimeError("Devre etiketleri benzersiz olmalıdır.")
        warnings: list[str] = []
        for s in specs:
            s.circuit.name = s.label
            if s.theory is None and s.compute_theory:
                try:
                    s.theory = ideal_distribution(s.circuit)
                except BranchLimitError:
                    warnings.append(f"{s.label}: kesin teorik dağılım hesaplanamadı (çok fazla dal).")
        shots = [s.shots or cfg.shots for s in specs]
        run = backend.run([s.circuit for s in specs], shots, seed=cfg.seed, **self.run_options(cfg))
        records = [
            CircuitRecord(s.label, s.circuit, c, s.theory, sh, dict(s.meta))
            for s, c, sh in zip(specs, run.counts, shots)
        ]
        analysis = self.analyze(cfg, records)
        backend_info = backend.describe()
        backend_info["job_ids"] = run.job_ids
        backend_info["run_metadata"] = run.metadata
        backend_info["run_options"] = {k: list(v) if isinstance(v, tuple) else v for k, v in self.run_options(cfg).items()}
        result = ExperimentResult(
            experiment_id=self.id,
            title=self.title,
            config=cfg,
            backend=backend_info,
            records=records,
            analysis=analysis,
            mathematics=self.mathematics(cfg),
            hypothesis_text=self.hypothesis(cfg),
            snapshots=self.snapshots(cfg, backend),
            warnings=warnings,
        )
        result.duration_s = time.perf_counter() - t0
        return result
