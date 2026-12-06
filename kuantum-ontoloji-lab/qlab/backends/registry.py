"""Arka uç kaydı: yerleşik arka uçlar + `qlab.backends` giriş noktası eklentileri.

Üçüncü taraf paketler pyproject.toml içinde şunu tanımlayarak yeni donanım ekleyebilir:

    [project.entry-points."qlab.backends"]
    ionq = "paketim.modul:kayit_fonksiyonu"

Kayıt fonksiyonu `register_backend(...)` çağrısı yapmalıdır.
"""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from dataclasses import dataclass, field
from importlib.metadata import entry_points
from typing import Any

from ..config import NoiseSpec
from .base import QuantumBackend


@dataclass
class BackendEntry:
    key: str
    label: str
    factory: Callable[..., QuantumBackend]
    description: str = ""
    kind: str = "simulator"  # simulator | fake_hardware | hardware | external
    requires: list[str] = field(default_factory=list)

    @property
    def available(self) -> bool:
        return all(importlib.util.find_spec(m) is not None for m in self.requires)


_REGISTRY: dict[str, BackendEntry] = {}
_PLUGINS_LOADED = False


def register_backend(key: str, label: str, factory: Callable[..., QuantumBackend], description: str = "", kind: str = "simulator", requires: list[str] | None = None) -> None:
    _REGISTRY[key] = BackendEntry(key, label, factory, description, kind, list(requires or []))


def _load_plugins() -> None:
    global _PLUGINS_LOADED
    if _PLUGINS_LOADED:
        return
    _PLUGINS_LOADED = True
    try:
        for ep in entry_points(group="qlab.backends"):
            try:
                ep.load()()
            except Exception:  # pragma: no cover - hatalı eklenti uygulamayı düşürmemeli
                continue
    except Exception:  # pragma: no cover
        pass


def available_backends(include_unavailable: bool = False) -> list[BackendEntry]:
    _load_plugins()
    return [e for e in _REGISTRY.values() if include_unavailable or e.available]


def create_backend(key: str, **kwargs: Any) -> QuantumBackend:
    _load_plugins()
    if key not in _REGISTRY:
        raise KeyError(f"Kayıtlı olmayan arka uç: {key!r}")
    entry = _REGISTRY[key]
    if not entry.available:
        raise ImportError(f"{entry.label} için gerekli paketler eksik: {entry.requires}")
    return entry.factory(**kwargs)


# --- yerleşik arka uçlar ------------------------------------------------
def _aer(noise: NoiseSpec | None = None, **_: Any) -> QuantumBackend:
    from .simulator import AerSimulatorBackend

    return AerSimulatorBackend(noise=noise)


def _aer_ideal(**_: Any) -> QuantumBackend:
    from .simulator import AerSimulatorBackend

    return AerSimulatorBackend(noise=NoiseSpec())


def _fake(fake_name: str = "FakeManilaV2", **_: Any) -> QuantumBackend:
    from .qiskit_adapter import make_fake_backend

    return make_fake_backend(fake_name)


def _ibm(backend_name: str | None = None, token: str | None = None, instance: str | None = None, **_: Any) -> QuantumBackend:
    from .ibm import IBMQuantumBackend

    return IBMQuantumBackend(backend_name=backend_name, token=token, instance=instance)


def _external(counts_by_name=None, **_: Any) -> QuantumBackend:
    from .external import ExternalCountsBackend

    return ExternalCountsBackend(counts_by_name or {})


register_backend("aer", "Aer simülatörü (seçili gürültü modeliyle)", _aer, "Qiskit Aer; kenar çubuğundaki gürültü ayarlarını kullanır.", "simulator", ["qiskit_aer"])
register_backend("aer_ideal", "Aer simülatörü (ideal)", _aer_ideal, "Gürültüsüz referans simülasyon.", "simulator", ["qiskit_aer"])
register_backend("fake", "Sahte donanım (IBM gürültü profili)", _fake, "Gerçek cihaz kalibrasyon verisiyle gürültü modeli; kimlik bilgisi gerekmez.", "fake_hardware", ["qiskit_ibm_runtime"])
register_backend("ibm", "IBM Quantum gerçek donanım", _ibm, "qiskit-ibm-runtime SamplerV2; token gerekir.", "hardware", ["qiskit_ibm_runtime"])
register_backend("external", "Harici donanım sonuçları (JSON)", _external, "Başka bir ortamda koşturulmuş sayımları içe aktarır.", "external", [])
