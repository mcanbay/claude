"""Qiskit Aer tabanlı simülatör arka ucu (ideal ya da gürültülü)."""

from __future__ import annotations

from typing import Any

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from ..config import NoiseSpec
from ..exact import only_final_measurements
from ..noise import apply_idle_relaxation, build_noise_model, describe_noise
from .base import BackendRunResult, QuantumBackend


class AerSimulatorBackend(QuantumBackend):
    """Aer simülatörü.

    Seçenekler (`run(..., **options)`):
        idle_relaxation=(T1_us, T2_us): devredeki `delay` komutlarını termal gevşeme
        kanalına çevirir (dekoherens deneyinin çevre modeli).
    """

    is_hardware = False

    def __init__(self, noise: NoiseSpec | None = None, method: str = "automatic", name: str | None = None):
        self.noise = noise or NoiseSpec()
        self.noise_model = build_noise_model(self.noise)
        self.method = method
        self.name = name or ("aer_ideal" if self.noise_model is None else f"aer_{self.noise.model}")
        self._sim = AerSimulator(method=method, noise_model=self.noise_model)

    def _prepare(self, circuits: list[QuantumCircuit], seed: int | None, options: dict[str, Any]) -> list[QuantumCircuit]:
        tcirc = transpile(circuits, self._sim, optimization_level=1, seed_transpiler=seed if seed is not None else 0)
        if isinstance(tcirc, QuantumCircuit):
            tcirc = [tcirc]
        relax = options.get("idle_relaxation")
        if relax:
            t1, t2 = relax
            tcirc = [apply_idle_relaxation(c, t1, t2) for c in tcirc]
        return tcirc

    def _simulator_for(self, circuits: list[QuantumCircuit], options: dict[str, Any]) -> AerSimulator:
        """Gürültülü ve yalnızca son-ölçümlü devrelerde yoğunluk matrisi yöntemi daha hızlıdır
        (tek simülasyon + örnekleme); aksi halde Aer otomatik seçer."""
        noisy = self.noise_model is not None or bool(options.get("idle_relaxation"))
        if self.method == "automatic" and noisy and all(c.num_qubits <= 10 and only_final_measurements(c) for c in circuits):
            return AerSimulator(method="density_matrix", noise_model=self.noise_model)
        return self._sim

    def _run_batch(self, circuits, shots, seed, **options) -> BackendRunResult:
        tcirc = self._prepare(circuits, seed, options)
        kwargs = {"shots": shots}
        if seed is not None:
            kwargs["seed_simulator"] = seed
        result = self._simulator_for(circuits, options).run(tcirc, **kwargs).result()
        counts = [dict(result.get_counts(i)) for i in range(len(tcirc))]
        return BackendRunResult(counts=counts, backend_name=self.name, is_hardware=False)

    def density_matrix(self, circuit: QuantumCircuit, **options: Any) -> np.ndarray | None:
        """Aer yoğunluk-matrisi yöntemiyle gürültülü son durum (ölçümler çıkarılır)."""
        if circuit.num_qubits > 10:
            return None
        qc = circuit.remove_final_measurements(inplace=False)
        sim = AerSimulator(method="density_matrix", noise_model=self.noise_model)
        t = transpile(qc, sim, optimization_level=0, seed_transpiler=0)
        relax = options.get("idle_relaxation")
        if relax:
            t = apply_idle_relaxation(t, *relax)
        t.save_density_matrix()
        res = sim.run(t, shots=1).result()
        return np.asarray(res.data(0)["density_matrix"])

    def describe(self) -> dict[str, Any]:
        d = super().describe()
        d.update({"simulator": "qiskit-aer AerSimulator", "method": self.method, "noise": describe_noise(self.noise)})
        return d
