"""Ölçüm bazları ve sayım (counts) verilerinden istatistiksel nicelikler."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from .config import BasisSpec

Counts = Mapping[str, int]


def append_basis_rotation(qc: QuantumCircuit, qubits: Iterable[int], basis: BasisSpec | tuple[float, float]) -> None:
    """Seçilen baz özdurumlarını hesaplama bazına döndüren dönüşümü ekler.

    n(θ, φ)·σ ölçümü için U† = R_y(−θ)·P(−φ) uygulanır; böylece |n+⟩ → |0⟩.
    """
    theta, phi = basis.direction() if isinstance(basis, BasisSpec) else basis
    for q in qubits:
        if abs(phi) > 1e-12:
            qc.p(-phi, q)
        if abs(theta) > 1e-12:
            qc.ry(-theta, q)


def measured_circuit(
    prep: QuantumCircuit,
    basis: BasisSpec | Sequence[BasisSpec | tuple[float, float]] | None = None,
    name: str | None = None,
) -> QuantumCircuit:
    """Hazırlık devresi + baz dönüşümü + tüm qubitlerin ölçümü (q_i → c_i).

    `basis` tek bir BasisSpec (tüm qubitler) ya da qubit başına bir liste olabilir.
    """
    n = prep.num_qubits
    qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(n, "c"), name=name or prep.name)
    qc.compose(prep, range(n), inplace=True)
    qc.barrier()
    if basis is not None:
        if isinstance(basis, (BasisSpec, tuple)):
            append_basis_rotation(qc, range(n), basis)
        else:
            for q, b in enumerate(basis):
                append_basis_rotation(qc, [q], b)
    qc.measure(range(n), range(n))
    return qc


def bit(key: str, index: int) -> int:
    """Sayım anahtarından c_index bitini okur (en sağdaki karakter c_0)."""
    key = key.replace(" ", "")
    return int(key[-1 - index])


def total(counts: Counts) -> int:
    return int(sum(counts.values()))


def probabilities(counts: Counts) -> dict[str, float]:
    n = total(counts)
    return {k: v / n for k, v in counts.items()} if n else {}


def marginal(dist: Mapping[str, float], indices: Sequence[int]) -> dict[str, float]:
    """Dağılımın verilen bitler üzerindeki marjinali (anahtar: c_{i_k} … c_{i_0})."""
    out: dict[str, float] = {}
    for key, v in dist.items():
        sub = "".join(str(bit(key, i)) for i in reversed(indices))
        out[sub] = out.get(sub, 0.0) + v
    return out


def parity_expectation(dist: Mapping[str, float], indices: Sequence[int] | None = None) -> float:
    """⟨Z_{i1} ⊗ … ⊗ Z_{ik}⟩ = Σ_b (−1)^{b_{i1}+…+b_{ik}} p(b)."""
    tot = sum(dist.values())
    if tot == 0:
        return 0.0
    acc = 0.0
    for key, v in dist.items():
        k = key.replace(" ", "")
        idx = range(len(k)) if indices is None else indices
        parity = sum(bit(k, i) for i in idx) % 2
        acc += (-1) ** parity * v
    return acc / tot


def prob_all_zero(dist: Mapping[str, float], indices: Sequence[int]) -> float:
    tot = sum(dist.values())
    if tot == 0:
        return 0.0
    return sum(v for k, v in dist.items() if all(bit(k, i) == 0 for i in indices)) / tot


def shannon_entropy(dist: Mapping[str, float]) -> float:
    p = np.array([v for v in dist.values() if v > 0], dtype=float)
    if p.size == 0:
        return 0.0
    p = p / p.sum()
    return float(-(p * np.log2(p)).sum())


def expectation_se(e: float, shots: int) -> float:
    """±1 değerli gözlemlenebilirin ortalamasının standart hatası √((1−E²)/N)."""
    return float(np.sqrt(max(1.0 - e * e, 0.0) / max(shots, 1)))


def proportion_se(p: float, shots: int) -> float:
    return float(np.sqrt(max(p * (1 - p), 0.0) / max(shots, 1)))
