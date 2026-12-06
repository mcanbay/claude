"""Gürültü modelleri: NoiseSpec → Qiskit Aer NoiseModel ve boşta (idle) gevşeme."""

from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit_aer.noise import (
    NoiseModel,
    QuantumError,
    ReadoutError,
    amplitude_damping_error,
    depolarizing_error,
    phase_damping_error,
    thermal_relaxation_error,
)

from .config import ConfigError, NoiseSpec

BASIS_GATES = ["rz", "sx", "x", "cx"]
ONE_QUBIT_NOISY = ["sx", "x"]
TWO_QUBIT_NOISY = ["cx"]

_UNIT_TO_US = {"s": 1e6, "ms": 1e3, "us": 1.0, "ns": 1e-3, "ps": 1e-6}


def _one_qubit_error(model: str, level: float) -> QuantumError | None:
    if level <= 0:
        return None
    if model == "depolarizing":
        return depolarizing_error(level, 1)
    if model == "amplitude_damping":
        return amplitude_damping_error(level)
    if model == "phase_damping":
        return phase_damping_error(level)
    if model == "combined":
        return depolarizing_error(level, 1).compose(phase_damping_error(level))
    return None


def build_noise_model(spec: NoiseSpec) -> NoiseModel | None:
    """NoiseSpec'ten Aer gürültü modeli üretir; ideal ise None.

    Kapı hataları fiziksel kapılara (sx, x, cx) eklenir; rz sanal kabul edilir.
    İki-qubit kapı hatası tek-qubit hatanın iki katı kuvvettedir (tipik donanım oranı).
    """
    spec.validate()
    if spec.is_ideal:
        return None
    nm = NoiseModel(basis_gates=BASIS_GATES)
    e1 = _one_qubit_error(spec.model, spec.level)
    if e1 is not None:
        nm.add_all_qubit_quantum_error(e1, ONE_QUBIT_NOISY)
        if spec.model == "depolarizing" or spec.model == "combined":
            e2 = depolarizing_error(min(2 * spec.level, 1.0), 2)
            if spec.model == "combined":
                e2 = e2.compose(e1.tensor(e1))
        else:
            e2 = e1.tensor(e1)
        nm.add_all_qubit_quantum_error(e2, TWO_QUBIT_NOISY)
    readout = spec.readout
    if spec.model == "readout":
        readout = spec.level if readout is None else readout
    elif spec.model == "combined" and readout is None:
        readout = spec.level / 2
    if readout:
        readout = min(readout, 0.5)
        nm.add_all_qubit_readout_error(ReadoutError([[1 - readout, readout], [readout, 1 - readout]]))
    return nm


def delay_in_us(duration: float, unit: str) -> float:
    if unit == "dt":
        raise ConfigError("'dt' birimli gecikmeler simülatörde desteklenmez; SI birimi kullanın.")
    return float(duration) * _UNIT_TO_US[unit]


def apply_idle_relaxation(circuit: QuantumCircuit, t1_us: float, t2_us: float) -> QuantumCircuit:
    """Devredeki `delay` komutlarını T1/T2 termal gevşeme kanallarıyla değiştirir.

    Deney devreleri donanıma taşınabilir kalır (gecikme gerçek donanımda fiziksel
    olarak bekleme demektir); simülatörde çevre bu fonksiyonla modellenir.
    """
    if t2_us > 2 * t1_us + 1e-12:
        raise ConfigError("Fiziksel kısıt: T2 ≤ 2·T1 olmalıdır.")
    out = circuit.copy_empty_like()
    for inst in circuit.data:
        op = inst.operation
        if op.name == "delay":
            t = delay_in_us(op.duration, op.unit)
            if t > 0:
                err = thermal_relaxation_error(t1_us, t2_us, t)
                for q in inst.qubits:
                    out.append(err.to_instruction(), [q])
        else:
            out.append(inst)
    return out


def describe_noise(spec: NoiseSpec) -> dict:
    nm = build_noise_model(spec)
    return {
        "spec": {"model": spec.model, "level": spec.level, "readout": spec.readout},
        "basis_gates": BASIS_GATES,
        "noisy_instructions": sorted(nm.noise_instructions) if nm else [],
    }
