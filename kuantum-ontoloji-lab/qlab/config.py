"""Deney yapılandırması: tekrarlanabilirlik için tüm parametrelerin tek kaynağı."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict, dataclass, field
from typing import Any

MIN_QUBITS = 1
MAX_QUBITS = 10
MAX_SHOTS = 1_000_000

STATE_KINDS = ("product", "ghz", "w", "bell", "uniform", "basis", "custom")
STATE_KIND_LABELS = {
    "product": "Çarpım durumu  cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩ (her qubit)",
    "ghz": "GHZ ailesi  cos(θ/2)|0…0⟩ + e^{iφ} sin(θ/2)|1…1⟩",
    "w": "W durumu",
    "bell": "Bell durumu (q0, q1)",
    "uniform": "Eşit süperpozisyon H^{⊗n}|0⟩",
    "basis": "Hesaplama bazı durumu |b⟩",
    "custom": "Özel genlik vektörü",
}
BELL_VARIANTS = ("phi+", "phi-", "psi+", "psi-")
BASIS_NAMES = ("Z", "X", "Y", "custom")
NOISE_MODELS = (
    "none",
    "depolarizing",
    "amplitude_damping",
    "phase_damping",
    "readout",
    "combined",
)
NOISE_LABELS = {
    "none": "Gürültüsüz (ideal)",
    "depolarizing": "Depolarizasyon",
    "amplitude_damping": "Genlik sönümü (T1 benzeri)",
    "phase_damping": "Faz sönümü (T2 benzeri)",
    "readout": "Okuma (ölçüm) hatası",
    "combined": "Birleşik (depolarizasyon + faz sönümü + okuma)",
}


class ConfigError(ValueError):
    """Geçersiz deney parametresi."""


@dataclass
class StateSpec:
    """Başlangıç kuantum durumu.

    θ (theta) genlikleri belirler: |α| = cos(θ/2), |β| = sin(θ/2).
    φ (phi) göreli fazdır: β = e^{iφ}|β|.
    """

    kind: str = "product"
    theta: float = math.pi / 2
    phi: float = 0.0
    bell_variant: str = "phi+"
    bitstring: str = ""
    amplitudes: str = ""

    def validate(self, n_qubits: int) -> None:
        if self.kind not in STATE_KINDS:
            raise ConfigError(f"Bilinmeyen durum türü: {self.kind!r}")
        if not (0.0 <= self.theta <= math.pi + 1e-12):
            raise ConfigError("θ, [0, π] aralığında olmalıdır.")
        if not math.isfinite(self.phi):
            raise ConfigError("φ sonlu bir sayı olmalıdır.")
        if self.kind == "bell":
            if n_qubits < 2:
                raise ConfigError("Bell durumu en az 2 qubit gerektirir.")
            if self.bell_variant not in BELL_VARIANTS:
                raise ConfigError(f"Bilinmeyen Bell varyantı: {self.bell_variant!r}")
        if self.kind == "basis":
            bs = self.bitstring or "0" * n_qubits
            if len(bs) != n_qubits or set(bs) - {"0", "1"}:
                raise ConfigError(
                    f"Bit dizisi {n_qubits} uzunlukta ve yalnızca 0/1 olmalıdır "
                    "(soldaki bit q_{n-1}, sağdaki q_0)."
                )
        if self.kind == "custom":
            from .states import parse_amplitudes  # döngüsel içe aktarmayı önler

            parse_amplitudes(self.amplitudes, n_qubits)

    @property
    def p0(self) -> float:
        """Tek qubit için |0⟩ olasılığı |α|² = cos²(θ/2)."""
        return math.cos(self.theta / 2) ** 2


@dataclass
class BasisSpec:
    """Ölçüm bazı. 'custom' için Bloch küresi yönü n(θ, φ) kullanılır."""

    name: str = "Z"
    theta: float = 0.0
    phi: float = 0.0

    def validate(self) -> None:
        if self.name not in BASIS_NAMES:
            raise ConfigError(f"Bilinmeyen ölçüm bazı: {self.name!r}")
        if self.name == "custom" and not (0.0 <= self.theta <= math.pi + 1e-12):
            raise ConfigError("Özel baz için θ, [0, π] aralığında olmalıdır.")

    def direction(self) -> tuple[float, float]:
        """Bazın Bloch küresindeki (θ, φ) yönü."""
        return {
            "Z": (0.0, 0.0),
            "X": (math.pi / 2, 0.0),
            "Y": (math.pi / 2, math.pi / 2),
            "custom": (self.theta, self.phi),
        }[self.name]

    def label(self) -> str:
        if self.name == "custom":
            return f"n(θ={math.degrees(self.theta):.1f}°, φ={math.degrees(self.phi):.1f}°)"
        return self.name


@dataclass
class NoiseSpec:
    """Simülatör gürültü modeli. `level` ∈ [0, 1] kanal kuvvetidir."""

    model: str = "none"
    level: float = 0.0
    readout: float | None = None

    def validate(self) -> None:
        if self.model not in NOISE_MODELS:
            raise ConfigError(f"Bilinmeyen gürültü modeli: {self.model!r}")
        if not (0.0 <= self.level <= 1.0):
            raise ConfigError("Gürültü seviyesi [0, 1] aralığında olmalıdır.")
        if self.readout is not None and not (0.0 <= self.readout <= 0.5):
            raise ConfigError("Okuma hatası [0, 0.5] aralığında olmalıdır.")

    @property
    def is_ideal(self) -> bool:
        return self.model == "none" or (self.level == 0.0 and not self.readout)


@dataclass
class ExperimentConfig:
    """Bir deney koşusunun tam ve serileştirilebilir tanımı."""

    experiment_id: str
    n_qubits: int = 1
    shots: int = 1024
    seed: int | None = 1234
    state: StateSpec = field(default_factory=StateSpec)
    basis: BasisSpec = field(default_factory=BasisSpec)
    noise: NoiseSpec = field(default_factory=NoiseSpec)
    params: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if not (MIN_QUBITS <= self.n_qubits <= MAX_QUBITS):
            raise ConfigError(f"Qubit sayısı {MIN_QUBITS}–{MAX_QUBITS} aralığında olmalıdır.")
        if not (1 <= self.shots <= MAX_SHOTS):
            raise ConfigError(f"Ölçüm sayısı 1–{MAX_SHOTS} aralığında olmalıdır.")
        if self.seed is not None and self.seed < 0:
            raise ConfigError("Tohum (seed) negatif olamaz.")
        self.state.validate(self.n_qubits)
        self.basis.validate()
        self.noise.validate()

    # --- serileştirme -------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ExperimentConfig":
        data = dict(data)
        return cls(
            experiment_id=data["experiment_id"],
            n_qubits=int(data.get("n_qubits", 1)),
            shots=int(data.get("shots", 1024)),
            seed=None if data.get("seed") is None else int(data["seed"]),
            state=StateSpec(**data.get("state", {})),
            basis=BasisSpec(**data.get("basis", {})),
            noise=NoiseSpec(**data.get("noise", {})),
            params=dict(data.get("params", {})),
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True, indent=2)

    @classmethod
    def from_json(cls, text: str) -> "ExperimentConfig":
        return cls.from_dict(json.loads(text))

    def fingerprint(self) -> str:
        """Parametrelerin kanonik SHA-256 parmak izi (tekrarlanabilirlik kimliği)."""
        canonical = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=True, default=str)
        return hashlib.sha256(canonical.encode()).hexdigest()
