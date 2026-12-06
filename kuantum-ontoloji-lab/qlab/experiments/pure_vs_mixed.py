"""Deney 3 — Saf süperpozisyon ile istatistiksel karışımın karşılaştırılması."""

from __future__ import annotations

import math

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.quantum_info import DensityMatrix, Operator

from .. import measurement as M
from ..analysis import dephase, l1_coherence, purity, von_neumann_entropy
from ..config import BasisSpec, StateSpec
from ..results import Analysis, Distribution, HypothesisOutcome, StateSnapshot
from ..stats import total_variation_distance
from ..states import preparation_circuit, target_statevector
from .base import CircuitSpec, Experiment, ParamSpec


class PureVsMixedExperiment(Experiment):
    id = "pure_vs_mixed"
    title = "Saf Durum ve İstatistiksel Karışım"
    summary = "Aynı Z-istatistiğine sahip saf süperpozisyon ile klasik karışım tamamlayıcı bazda ayrışır mı?"
    uses_state = True
    uses_basis = True
    default_state = StateSpec(kind="product", theta=math.pi / 2, phi=0.0)
    default_basis = "X"
    params = (
        ParamSpec("mixing", "Karışım oranı λ (1 = tam karışım)", "float", 1.0, 0.0, 1.0, 0.05),
        ParamSpec("ensemble_size", "Topluluk üyesi sayısı K", "int", 64, 4, 512,
                  help="Karışım, K adet rastgele seçilmiş hazırlığın (klasik rastgelelik) birleşimiyle gerçekleştirilir."),
    )

    # --- teori ----------------------------------------------------------
    def _rho_pure(self, cfg) -> DensityMatrix:
        return DensityMatrix(target_statevector(cfg.state, cfg.n_qubits))

    def _rho_mixed(self, cfg) -> DensityMatrix:
        lam = self.p(cfg)["mixing"]
        rp = self._rho_pure(cfg)
        return DensityMatrix((1 - lam) * rp.data + lam * dephase(rp).data)

    def _basis_probs(self, rho: DensityMatrix, basis: BasisSpec, n: int) -> dict[str, float]:
        rot = QuantumCircuit(n)
        M.append_basis_rotation(rot, range(n), basis)
        U = Operator(rot).data
        diag = np.real(np.diag(U @ rho.data @ U.conj().T))
        return {format(i, f"0{n}b"): float(v) for i, v in enumerate(diag) if v > 1e-12}

    # --- devreler -------------------------------------------------------
    def _member_circuit(self, n: int, bits: int | None, prep: QuantumCircuit, basis: BasisSpec | None) -> QuantumCircuit:
        qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(n, "c"))
        if bits is None:
            qc.compose(prep, range(n), inplace=True)
        else:
            for q in range(n):
                if (bits >> q) & 1:
                    qc.x(q)
        qc.barrier()
        if basis is not None:
            M.append_basis_rotation(qc, range(n), basis)
        qc.measure(range(n), range(n))
        return qc

    def build(self, cfg):
        p = self.p(cfg)
        n = cfg.n_qubits
        prep = preparation_circuit(cfg.state, n)
        probs = np.abs(target_statevector(cfg.state, n).data) ** 2
        probs = probs / probs.sum()
        rng = np.random.default_rng(cfg.seed)
        K = p["ensemble_size"]
        member_shots = max(1, math.ceil(cfg.shots / K))
        specs = [
            CircuitSpec("saf | Z", M.measured_circuit(prep, BasisSpec("Z")), meta={"group": "saf | Z"}),
            CircuitSpec(f"saf | B={cfg.basis.label()}", M.measured_circuit(prep, cfg.basis), meta={"group": "saf | B"}),
        ]
        draws = []
        for k in range(K):
            if rng.random() < p["mixing"]:
                draws.append(int(rng.choice(len(probs), p=probs)))
            else:
                draws.append(None)
        for k, b in enumerate(draws):
            tag = "saf" if b is None else format(b, f"0{n}b")
            for grp, basis in (("karışım | Z", BasisSpec("Z")), ("karışım | B", cfg.basis)):
                specs.append(
                    CircuitSpec(
                        f"{grp} #{k:03d}",
                        self._member_circuit(n, b, prep, basis),
                        shots=member_shots,
                        compute_theory=False,
                        meta={"group": grp, "member": tag},
                    )
                )
        return specs

    def representative_circuit(self, cfg):
        return preparation_circuit(cfg.state, cfg.n_qubits)

    def snapshots(self, cfg, backend):
        rp, rm = self._rho_pure(cfg), self._rho_mixed(cfg)
        sv = target_statevector(cfg.state, cfg.n_qubits).data
        return [
            StateSnapshot("saf durum |ψ⟩⟨ψ|", rp.data, sv),
            StateSnapshot(f"karışım ρ (λ={self.p(cfg)['mixing']:.2f})", rm.data, None),
        ]

    def mathematics(self, cfg):
        return r"""
**Saf süperpozisyon** $|\psi\rangle=\sum_b c_b|b\rangle$, yoğunluk matrisi $\rho_{\text{saf}}=|\psi\rangle\langle\psi|$ — köşegen dışı
terimler (koherenslar) $c_b c_{b'}^*$ sıfırdan farklıdır.

**İstatistiksel (klasik) karışım.** Sistem *kesin* bir $|b\rangle$ durumunda hazırlanır; hangisi olduğunu yalnızca $p_b=|c_b|^2$ olasılığıyla biliriz:
$$\rho_{\text{kar}}=\sum_b p_b\,|b\rangle\langle b| = \Delta(\rho_{\text{saf}}) .$$
Kısmi karışım: $\rho_\lambda=(1-\lambda)\rho_{\text{saf}}+\lambda\,\Delta(\rho_{\text{saf}})$.

**Z bazında ayırt edilemezlik.** $\langle b|\rho_{\text{saf}}|b\rangle=\langle b|\rho_{\text{kar}}|b\rangle=p_b$ — her iki topluluk da aynı $Z$ istatistiğini verir.

**Tamamlayıcı bazda ayrışma.** $U$ baz dönüşümü ile $P_B(k)=\langle k|U\rho U^\dagger|k\rangle$; koherenslar ancak burada katkı verir.
Tek qubit $|+\rangle$ için: $X$ ölçümünde saf durum $P(+)=1$, karışım $P(+)=1/2$.

**Ölçütler.** Saflık $\mathrm{Tr}\rho^2$ (saf: 1, $n$ qubit tam karışık: $2^{-n}$), von Neumann entropisi $S(\rho)=-\mathrm{Tr}\rho\log_2\rho$,
$\ell_1$-koherens $C_{\ell_1}=\sum_{i\ne j}|\rho_{ij}|$.

**Deneysel gerçekleştirme.** Karışım, her biri $p_b$ olasılığıyla seçilen $K$ hesaplama-bazı hazırlığının birleştirilmesiyle — yani gerçek klasik
rastgelelikle — üretilir. Bu, "sistem aslında belirli bir durumdadır, biz bilmiyoruz" (cehalet yorumu) modelinin fiziksel karşılığıdır.
"""

    def hypothesis(self, cfg):
        return (
            "**H₁:** Süperpozisyon, 'sistem belirli ama bilinmeyen bir durumdadır' şeklindeki klasik karışımla özdeş değildir: "
            "iki topluluk Z bazında aynı istatistiği verirken, tamamlayıcı bir bazda ölçülebilir biçimde ayrışır.\n\n"
            "**H₀:** Süperpozisyon yalnızca bilgisizliğin ifadesidir; iki topluluk her bazda aynı istatistiği verir.\n\n"
            "**Ölçüt:** Kuramsal olarak en iyi ayırt edici olay A = {k : p_saf(k) > p_kar(k)} için B bazında "
            "D_A = p̂_saf(A) − p̂_kar(A) ≥ max(0.1, 3σ) ise H₁ desteklenir (Z bazında kuramsal TVD = 0). "
            "Teorik B-bazı ayrımı < 0.05 ise (ör. baz Z seçilmişse) hipotez bu yapılandırmada test edilemez."
        )

    def analyze(self, cfg, records):
        groups: dict[str, dict[str, int]] = {}
        for r in records:
            g = r.meta["group"]
            agg = groups.setdefault(g, {})
            for k, v in r.counts.items():
                agg[k] = agg.get(k, 0) + v
        n = cfg.n_qubits
        rp, rm = self._rho_pure(cfg), self._rho_mixed(cfg)
        th = {
            "saf | Z": self._basis_probs(rp, BasisSpec("Z"), n),
            "saf | B": self._basis_probs(rp, cfg.basis, n),
            "karışım | Z": self._basis_probs(rm, BasisSpec("Z"), n),
            "karışım | B": self._basis_probs(rm, cfg.basis, n),
        }
        tvd_z = total_variation_distance(groups["saf | Z"], groups["karışım | Z"])
        tvd_b = total_variation_distance(groups["saf | B"], groups["karışım | B"])
        tvd_z_th = total_variation_distance(th["saf | Z"], th["karışım | Z"])
        tvd_b_th = total_variation_distance(th["saf | B"], th["karışım | B"])
        # Teori-yönlü ayrım: A = {k : p_saf(k) > p_kar(k)}; D_A = p̂_saf(A) − p̂_kar(A).
        # Optimal klasik ayırt edici olayı kullanır; seyrek (2^n ≫ N) dağılımlarda da yansız ve düşük varyanslıdır.
        A = {k for k in set(th["saf | B"]) | set(th["karışım | B"]) if th["saf | B"].get(k, 0) > th["karışım | B"].get(k, 0) + 1e-12}
        n_p, n_m = sum(groups["saf | B"].values()), sum(groups["karışım | B"].values())
        pa = sum(v for k, v in groups["saf | B"].items() if k in A) / max(n_p, 1)
        qa = sum(v for k, v in groups["karışım | B"].items() if k in A) / max(n_m, 1)
        d_a = pa - qa
        d_a_se = math.sqrt(pa * (1 - pa) / max(n_p, 1) + qa * (1 - qa) / max(n_m, 1)) or 1.0 / max(n_p, 1)
        # Z bazı: qubit başına marjinal TVD'lerin ortalaması (tam dağılım seyrekse daha anlamlı)
        zq = [total_variation_distance(M.marginal(groups["saf | Z"], [q]), M.marginal(groups["karışım | Z"], [q])) for q in range(n)]
        sparse = len(th["saf | Z"]) > cfg.shots / 5
        metrics = {
            "TVD(saf, karışım) | Z — deney": tvd_z,
            "TVD(saf, karışım) | Z — teori": tvd_z_th,
            "ortalama qubit-marjinal TVD | Z — deney": float(np.mean(zq)),
            f"TVD(saf, karışım) | {cfg.basis.label()} — deney": tvd_b,
            f"TVD(saf, karışım) | {cfg.basis.label()} — teori": tvd_b_th,
            f"teori-yönlü ayrım D_A | {cfg.basis.label()} — deney": d_a,
            "D_A standart hata": d_a_se,
            "saflık Tr(ρ²) — saf": purity(rp),
            "saflık Tr(ρ²) — karışım": purity(rm),
            "von Neumann entropisi — saf [bit]": von_neumann_entropy(rp),
            "von Neumann entropisi — karışım [bit]": von_neumann_entropy(rm),
            "l1-koherens — saf": l1_coherence(rp),
            "l1-koherens — karışım": l1_coherence(rm),
        }
        if tvd_b_th < 0.05:
            supported = None
            evidence = (
                f"Teorik B-bazı ayrımı yalnızca {tvd_b_th:.3f}: seçilen baz/durum koherensları görünür kılmıyor "
                "(ör. Z bazı ya da hesaplama-bazı durumu). Farklı bir baz seçin."
            )
        else:
            supported = bool(d_a >= 0.1 and d_a > 3 * d_a_se)
            evidence = f"D_A = {d_a:.4f} ± {d_a_se:.4f} (teori {tvd_b_th:.4f}); eşik max(0.1, 3σ = {3 * d_a_se:.4f})"
        label_b = cfg.basis.label()
        dists = [
            Distribution("saf | Z", groups["saf | Z"], th["saf | Z"]),
            Distribution("karışım | Z", groups["karışım | Z"], th["karışım | Z"]),
            Distribution(f"saf | {label_b}", groups["saf | B"], th["saf | B"]),
            Distribution(f"karışım | {label_b}", groups["karışım | B"], th["karışım | B"]),
        ]
        members = [r.meta["member"] for r in records if r.meta["group"] == "karışım | Z"]
        member_table = {}
        for m in members:
            member_table[m] = member_table.get(m, 0) + 1
        inf = [
            f"Z bazında iki topluluk kuramsal olarak özdeş (teori TVD = {tvd_z_th:.3f}); qubit marjinalleri arasındaki "
            f"ortalama TVD = {float(np.mean(zq)):.3f}."
            + (" Tam dağılım seyrek olduğundan (2^n ≳ ölçüm) tam TVD örnekleme nedeniyle büyük görünür; marjinallere bakınız." if sparse else ""),
            f"{label_b} bazında teori-yönlü ayrım D_A = {d_a:.3f} ± {d_a_se:.3f} (teori {tvd_b_th:.3f}). Fark, saf durumun köşegen dışı "
            "koherens terimlerinden kaynaklanır; karışımda bu terimler yoktur.",
            f"Saflık: saf {purity(rp):.3f} — karışım {purity(rm):.3f}; entropi: {von_neumann_entropy(rp):.3f} → "
            f"{von_neumann_entropy(rm):.3f} bit.",
            "Sonuç, 'süperpozisyondaki sistem aslında bir değerdedir, sadece biz bilmiyoruz' okumasının — en azından "
            "bu basit cehalet modeli biçiminde — deneysel öngörüleri yanlış olduğunu gösterir. (Bu, gizli değişken "
            "kuramlarının tamamını dışlamaz; onlar için Bell deneyine bakınız.)",
            f"Karışım {len(members)} topluluk üyesiyle gerçekleştirildi; sonlu K kendi örnekleme hatasını ekler.",
        ]
        return Analysis(
            metrics=metrics,
            distributions=dists,
            tables={"topluluk_uyeleri": [{"hazırlık": k, "adet": v} for k, v in sorted(member_table.items())]},
            hypothesis=HypothesisOutcome(
                "Süperpozisyon, aynı Z-istatistiğine sahip klasik karışımdan tamamlayıcı bazda ayrışır.",
                "D_A ≥ max(0.1, 3σ)",
                supported,
                evidence,
            ),
            summary=(
                f"Z bazında (teori TVD = {tvd_z_th:.3f}) ayırt edilemeyen iki topluluk, {label_b} bazında D_A = {d_a:.3f} ile ayrıştı. "
                f"Karışım oranı λ = {self.p(cfg)['mixing']:.2f}, topluluk üyesi K = {self.p(cfg)['ensemble_size']}."
            ),
            inferences=inf,
        )
