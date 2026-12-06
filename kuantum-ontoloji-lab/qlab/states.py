"""Kuantum durum hazırlama: genlikler, göreli faz ve çok-qubit aileleri.

Bit sıralaması Qiskit kuralını izler: |b_{n-1} … b_1 b_0⟩, yani bit dizisinin en
sağındaki karakter q_0'a karşılık gelir.
"""

from __future__ import annotations

import cmath
import math
import re

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

from .config import ConfigError, StateSpec

_POLAR = re.compile(r"^\s*([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*(?:@|∠)\s*([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*$")


def _parse_one(token: str) -> complex:
    token = token.strip()
    m = _POLAR.match(token)
    if m:  # kutupsal biçim: r@derece veya r∠derece
        r, deg = float(m.group(1)), float(m.group(2))
        return cmath.rect(r, math.radians(deg))
    token = token.replace(" ", "").replace("i", "j")
    try:
        return complex(token)
    except ValueError as exc:
        raise ConfigError(f"Genlik ayrıştırılamadı: {token!r}") from exc


def parse_amplitudes(text: str, n_qubits: int) -> np.ndarray:
    """Virgül/noktalı virgül/satır ile ayrılmış genlikleri normalize vektöre çevirir.

    Desteklenen biçimler: ``0.5``, ``-0.3``, ``0.5+0.5j``, ``1j``, ``0.7@45``
    (büyüklük @ derece cinsinden faz).
    """
    if not text or not text.strip():
        raise ConfigError("Özel genlik listesi boş.")
    tokens = [t for t in re.split(r"[,;\n]+", text) if t.strip()]
    dim = 2**n_qubits
    if len(tokens) != dim:
        raise ConfigError(f"{n_qubits} qubit için tam {dim} genlik gerekir; {len(tokens)} verildi.")
    vec = np.array([_parse_one(t) for t in tokens], dtype=complex)
    norm = np.linalg.norm(vec)
    if norm < 1e-12:
        raise ConfigError("Genlik vektörü sıfır olamaz.")
    return vec / norm


def preparation_circuit(spec: StateSpec, n_qubits: int) -> QuantumCircuit:
    """Durumu |0…0⟩'dan hazırlayan, ölçümsüz ve tersinir bir devre döndürür."""
    spec.validate(n_qubits)
    qc = QuantumCircuit(n_qubits, name="hazırlık")
    kind = spec.kind
    if kind == "product":
        for q in range(n_qubits):
            qc.ry(spec.theta, q)
            qc.p(spec.phi, q)
    elif kind == "ghz":
        qc.ry(spec.theta, 0)
        qc.p(spec.phi, 0)
        for q in range(n_qubits - 1):
            qc.cx(q, q + 1)
    elif kind == "bell":
        v = spec.bell_variant
        if v in ("phi-", "psi-"):
            qc.x(0)
        qc.h(0)
        qc.cx(0, 1)
        if v in ("psi+", "psi-"):
            qc.x(1)
    elif kind == "w":
        qc.append(StatePreparation(w_state_vector(n_qubits)), range(n_qubits))
    elif kind == "uniform":
        qc.h(range(n_qubits))
    elif kind == "basis":
        bits = spec.bitstring or "0" * n_qubits
        for q, b in enumerate(reversed(bits)):
            if b == "1":
                qc.x(q)
    elif kind == "custom":
        qc.append(StatePreparation(parse_amplitudes(spec.amplitudes, n_qubits)), range(n_qubits))
    return qc


def w_state_vector(n_qubits: int) -> np.ndarray:
    """|W_n⟩ = (|0…01⟩ + |0…10⟩ + … + |10…0⟩)/√n ; n=1 için |1⟩."""
    vec = np.zeros(2**n_qubits, dtype=complex)
    for q in range(n_qubits):
        vec[1 << q] = 1.0
    return vec / np.linalg.norm(vec)


def target_statevector(spec: StateSpec, n_qubits: int) -> Statevector:
    """Hazırlanan ideal durum vektörü."""
    return Statevector(preparation_circuit(spec, n_qubits))


def single_qubit_amplitudes(theta: float, phi: float) -> tuple[complex, complex]:
    """(α, β) = (cos(θ/2), e^{iφ} sin(θ/2))."""
    return complex(math.cos(theta / 2)), cmath.exp(1j * phi) * math.sin(theta / 2)


def theta_from_p0(p0: float) -> float:
    """|α|² = p0 olacak şekilde θ = 2·arccos(√p0)."""
    p0 = min(max(p0, 0.0), 1.0)
    return 2.0 * math.acos(math.sqrt(p0))


def ket_label(index: int, n_qubits: int) -> str:
    return "|" + format(index, f"0{n_qubits}b") + "⟩"


def dirac_notation(vec: np.ndarray, n_qubits: int, tol: float = 1e-6, max_terms: int = 12) -> str:
    """Durum vektörünün okunabilir Dirac gösterimi."""
    terms = []
    for i, a in enumerate(np.asarray(vec)):
        if abs(a) > tol:
            terms.append(f"({a.real:+.3f}{a.imag:+.3f}i){ket_label(i, n_qubits)}")
    if len(terms) > max_terms:
        terms = terms[:max_terms] + [f"… (+{len(terms) - max_terms} terim)"]
    return " ".join(terms) if terms else "0"
