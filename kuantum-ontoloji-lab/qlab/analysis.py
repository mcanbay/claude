"""Kuantum durum analizi: saflık, entropi, koherens, dolanıklık ve Bloch vektörleri.

Durum argümanları Statevector, DensityMatrix ya da numpy dizisi olabilir.
"""

from __future__ import annotations

import numpy as np
import qutip
from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace, state_fidelity

PAULI = {
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def as_density(state) -> DensityMatrix:
    if isinstance(state, DensityMatrix):
        return state
    if isinstance(state, Statevector):
        return DensityMatrix(state)
    arr = np.asarray(state)
    if arr.ndim == 1:
        return DensityMatrix(Statevector(arr))
    return DensityMatrix(arr)


def n_qubits_of(state) -> int:
    return int(round(np.log2(as_density(state).dim)))


def reduced(state, keep: list[int]) -> DensityMatrix:
    """Verilen qubitler dışındakileri izleyerek (trace out) indirgenmiş durum."""
    rho = as_density(state)
    n = n_qubits_of(rho)
    trace_out = [q for q in range(n) if q not in keep]
    return partial_trace(rho, trace_out) if trace_out else rho


def bloch_vector(rho_1q) -> tuple[float, float, float]:
    m = as_density(rho_1q).data
    return tuple(float(np.real(np.trace(m @ PAULI[a]))) for a in "XYZ")  # type: ignore[return-value]


def bloch_vectors(state) -> list[tuple[float, float, float]]:
    n = n_qubits_of(state)
    return [bloch_vector(reduced(state, [q])) for q in range(n)]


def purity(state) -> float:
    m = as_density(state).data
    return float(np.real(np.trace(m @ m)))


def von_neumann_entropy(state) -> float:
    """S(ρ) = −Tr ρ log₂ ρ (bit)."""
    ev = np.linalg.eigvalsh(as_density(state).data)
    ev = ev[ev > 1e-12]
    return float(-(ev * np.log2(ev)).sum())


def l1_coherence(state) -> float:
    """C_l1(ρ) = Σ_{i≠j} |ρ_ij| (hesaplama bazında)."""
    m = as_density(state).data
    return float(np.abs(m).sum() - np.abs(np.diag(m)).sum())


def dephase(state) -> DensityMatrix:
    """Hesaplama bazında tam faz bozumu: Δ(ρ) = diag(ρ)."""
    m = as_density(state).data
    return DensityMatrix(np.diag(np.diag(m)))


def relative_entropy_coherence(state) -> float:
    """C_r(ρ) = S(Δ(ρ)) − S(ρ)."""
    return von_neumann_entropy(dephase(state)) - von_neumann_entropy(state)


def entanglement_entropy(state, subsystem: list[int]) -> float:
    """Saf durumda bipartit dolanıklık entropisi S(ρ_A); karışık durumda yalnızca üst sınır."""
    return von_neumann_entropy(reduced(state, subsystem))


def to_qutip(state) -> qutip.Qobj:
    rho = as_density(state)
    n = n_qubits_of(rho)
    # Qiskit küçük-endian, QuTiP büyük-endian: qubit sırasını ters çevir.
    m = rho.reverse_qargs().data
    return qutip.Qobj(m, dims=[[2] * n, [2] * n])


def concurrence(state) -> float:
    """İki qubit Wootters eşleşmesi (QuTiP ile)."""
    if n_qubits_of(state) != 2:
        raise ValueError("Concurrence yalnızca 2 qubit için tanımlıdır.")
    return float(qutip.concurrence(to_qutip(state)))


def partial_transpose(state, subsystem: list[int]) -> np.ndarray:
    rho = as_density(state)
    n = n_qubits_of(rho)
    t = rho.data.reshape([2] * (2 * n))
    # Qiskit ekseni: indeks k ↔ qubit n-1-k (satır), n + (n-1-k) (sütun)
    perm = list(range(2 * n))
    for q in subsystem:
        r, c = n - 1 - q, 2 * n - 1 - q
        perm[r], perm[c] = perm[c], perm[r]
    return t.transpose(perm).reshape(2**n, 2**n)


def negativity(state, subsystem: list[int]) -> float:
    """N(ρ) = (‖ρ^{T_A}‖₁ − 1)/2; N > 0 ⇒ dolanık (PPT ölçütü)."""
    ev = np.linalg.eigvalsh(partial_transpose(state, subsystem))
    return float((np.abs(ev).sum() - 1) / 2)


def log_negativity(state, subsystem: list[int]) -> float:
    return float(np.log2(2 * negativity(state, subsystem) + 1))


def fidelity(a, b) -> float:
    return float(state_fidelity(as_density(a), as_density(b), validate=False))


def ghz_fidelity(state, theta: float = np.pi / 2, phi: float = 0.0) -> float:
    n = n_qubits_of(state)
    vec = np.zeros(2**n, dtype=complex)
    vec[0] = np.cos(theta / 2)
    vec[-1] = np.exp(1j * phi) * np.sin(theta / 2)
    return fidelity(state, Statevector(vec))


def state_summary(state) -> dict[str, float]:
    """Herhangi bir durum için temel nicelikler."""
    n = n_qubits_of(state)
    out = {
        "saflık Tr(ρ²)": purity(state),
        "von Neumann entropisi S(ρ) [bit]": von_neumann_entropy(state),
        "l1-koherens": l1_coherence(state),
        "göreli entropi koherensi": relative_entropy_coherence(state),
    }
    if n >= 2:
        half = list(range(n // 2))
        out["dolanıklık entropisi S(q0)"] = entanglement_entropy(state, [0])
        out[f"negatiflik (q0…q{n // 2 - 1} | geri kalan)"] = negativity(state, half)
    if n == 2:
        out["concurrence"] = concurrence(state)
    return out
