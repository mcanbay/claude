"""İdeal (gürültüsüz) ölçüm dağılımlarının kesin hesabı.

Ara-devre ölçümleri, sıfırlama ve klasik koşullu işlemler (if_test) dal-dal
(branch) durum vektörü simülasyonu ile tam olarak hesaplanır. Yalnızca son
ölçümleri olan devreler için hızlı yol kullanılır.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Clbit, ClassicalRegister, IfElseOp
from qiskit.quantum_info import Operator, Statevector

_SKIP = {"barrier", "delay"}


class BranchLimitError(RuntimeError):
    """Dal sayısı sınırı aşıldı (ör. çok sayıda ara ölçüm)."""


def only_final_measurements(circ: QuantumCircuit) -> bool:
    measured: set = set()
    for inst in circ.data:
        name = inst.operation.name
        if name == "measure":
            measured.update(inst.qubits)
        elif name in _SKIP:
            continue
        elif isinstance(inst.operation, IfElseOp) or name in ("reset",):
            return False
        elif measured.intersection(inst.qubits):
            return False
    return True


def _key(bits: list[int]) -> str:
    return "".join(str(b) for b in reversed(bits))


def ideal_distribution(circ: QuantumCircuit, max_branches: int = 4096, tol: float = 1e-12) -> dict[str, float]:
    """Klasik register üzerinde ideal olasılık dağılımı {bit dizisi: olasılık}."""
    n_cl = circ.num_clbits
    if n_cl == 0:
        raise ValueError("Devrede klasik bit yok.")
    if only_final_measurements(circ):
        return _fast_final(circ, tol)
    branches: list[tuple[np.ndarray, float, list[int]]] = [
        (Statevector.from_int(0, 2**circ.num_qubits).data.copy(), 1.0, [0] * n_cl)
    ]
    qmap = {q: i for i, q in enumerate(circ.qubits)}
    cmap = {c: i for i, c in enumerate(circ.clbits)}
    branches = _walk(circ, qmap, cmap, branches, circ.num_qubits, max_branches, tol)
    dist: dict[str, float] = {}
    for _, p, bits in branches:
        k = _key(bits)
        dist[k] = dist.get(k, 0.0) + p
    return {k: v for k, v in dist.items() if v > tol}


def _fast_final(circ: QuantumCircuit, tol: float) -> dict[str, float]:
    body = QuantumCircuit(circ.num_qubits)
    pairs: list[tuple[int, int]] = []
    for inst in circ.data:
        name = inst.operation.name
        if name == "measure":
            pairs.append((circ.find_bit(inst.qubits[0]).index, circ.find_bit(inst.clbits[0]).index))
        elif name in _SKIP:
            continue
        else:
            body.append(inst.operation, [circ.find_bit(q).index for q in inst.qubits])
    sv = Statevector(body)
    if not pairs:
        return {"0" * circ.num_clbits: 1.0}
    last: dict[int, int] = {}
    for q, c in pairs:
        last[c] = q
    clbits = sorted(last)
    qargs = [last[c] for c in clbits]
    probs = sv.probabilities(qargs)
    dist: dict[str, float] = {}
    for idx, p in enumerate(probs):
        if p <= tol:
            continue
        bits = [0] * circ.num_clbits
        for j, c in enumerate(clbits):
            bits[c] = (idx >> j) & 1
        k = _key(bits)
        dist[k] = dist.get(k, 0.0) + float(p)
    return dist


def _project(state: np.ndarray, qubit: int, value: int, n: int) -> tuple[np.ndarray, float]:
    idx = np.arange(state.size)
    mask = ((idx >> qubit) & 1) == value
    proj = np.where(mask, state, 0)
    p = float(np.vdot(proj, proj).real)
    if p > 0:
        proj = proj / np.sqrt(p)
    return proj, p


def _condition_true(cond, cmap, bits) -> bool:
    target, value = cond
    if isinstance(target, Clbit):
        return bits[cmap[target]] == int(value)
    if isinstance(target, ClassicalRegister):
        reg_val = sum(bits[cmap[c]] << i for i, c in enumerate(target))
        return reg_val == int(value)
    raise NotImplementedError("Yalnızca (bit|register, değer) koşulları desteklenir.")


def _walk(circ, qmap, cmap, branches, n, max_branches, tol):
    for inst in circ.data:
        op = inst.operation
        name = op.name
        qs = [qmap[q] for q in inst.qubits]
        if name in _SKIP:
            continue
        if name == "measure":
            c = cmap[inst.clbits[0]]
            new = []
            for state, p, bits in branches:
                for v in (0, 1):
                    st, pv = _project(state, qs[0], v, n)
                    if pv * p > tol:
                        b2 = list(bits)
                        b2[c] = v
                        new.append((st, p * pv, b2))
            branches = new
        elif name == "reset":
            new = []
            for state, p, bits in branches:
                for v in (0, 1):
                    st, pv = _project(state, qs[0], v, n)
                    if pv * p > tol:
                        if v == 1:
                            idx = np.arange(st.size)
                            st = st[idx ^ (1 << qs[0])]
                        new.append((st, p * pv, bits))
            branches = new
        elif isinstance(op, IfElseOp):
            true_body, false_body = op.blocks[0], (op.blocks[1] if len(op.blocks) > 1 else None)
            new = []
            for br in branches:
                body = true_body if _condition_true(op.condition, cmap, br[2]) else false_body
                if body is None:
                    new.append(br)
                    continue
                sub_q = {bq: qmap[oq] for bq, oq in zip(body.qubits, inst.qubits)}
                sub_c = {bc: cmap[oc] for bc, oc in zip(body.clbits, inst.clbits)}
                new.extend(_walk(body, sub_q, sub_c, [br], n, max_branches, tol))
            branches = new
        else:
            mat = Operator(op)
            new = []
            for state, p, bits in branches:
                sv = Statevector(state).evolve(mat, qargs=qs)
                new.append((sv.data, p, bits))
            branches = new
        if len(branches) > max_branches:
            raise BranchLimitError(f"Dal sayısı {max_branches} sınırını aştı.")
    return branches
