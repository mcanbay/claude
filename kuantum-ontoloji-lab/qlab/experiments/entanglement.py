"""Deney 4 — Kuantum dolanıklığı: korelasyonlar, tanıklar ve sinyal-yok ilkesi."""

from __future__ import annotations

import math

import numpy as np

from .. import measurement as M
from ..analysis import (
    bloch_vectors,
    concurrence,
    entanglement_entropy,
    ghz_fidelity,
    negativity,
    purity,
    reduced,
)
from ..config import BasisSpec, StateSpec
from ..results import Analysis, Distribution, HypothesisOutcome
from ..states import dirac_notation, preparation_circuit, target_statevector
from .base import CircuitSpec, Experiment
from .common import fmt


class EntanglementExperiment(Experiment):
    id = "entanglement"
    title = "Kuantum Dolanıklığı"
    default_qubits = 2
    summary = "GHZ/Bell/W durumlarında korelasyonlar, dolanıklık tanıkları ve sinyal-yok testi."
    min_qubits = 2
    uses_state = True
    uses_basis = True
    default_state = StateSpec(kind="ghz", theta=math.pi / 2, phi=0.0)

    def _ghz_phase(self, cfg) -> float:
        st = cfg.state
        if st.kind == "ghz":
            return st.phi
        if st.kind == "bell" and st.bell_variant == "phi-":
            return math.pi
        return 0.0

    def representative_circuit(self, cfg):
        return preparation_circuit(cfg.state, cfg.n_qubits)

    def build(self, cfg):
        n = cfg.n_qubits
        prep = preparation_circuit(cfg.state, n)
        specs = [CircuitSpec(f"tüm {b}", M.measured_circuit(prep, BasisSpec(b)), meta={"basis": b}) for b in "ZXY"]
        if cfg.basis.name == "custom":
            specs.append(CircuitSpec(f"tüm {cfg.basis.label()}", M.measured_circuit(prep, cfg.basis), meta={"basis": "B"}))
        # GHZ parite salınımı: tüm qubitler σ(ϑ_k) = cos ϑ_k X + sin ϑ_k Y, ϑ_k = (φ + kπ)/n, k = 0…n−1
        phi = self._ghz_phase(cfg)
        for k in range(n):
            vt = (phi + k * math.pi) / n
            specs.append(CircuitSpec(f"GHZ paritesi k={k}", M.measured_circuit(prep, [(math.pi / 2, vt)] * n), meta={"basis": f"P{k}", "k": k}))
        # sinyal-yok: yalnızca q0 X bazında, diğerleri Z
        ns_bases = [BasisSpec("X")] + [BasisSpec("Z")] * (n - 1)
        specs.append(CircuitSpec("sinyal-yok (q0: X, diğerleri: Z)", M.measured_circuit(prep, ns_bases), meta={"basis": "NS"}))
        return specs

    def mathematics(self, cfg):
        return r"""
**Ayrılabilirlik.** Bir durum $\rho=\sum_i p_i\,\rho_i^{(1)}\otimes\cdots\otimes\rho_i^{(n)}$ biçiminde yazılabiliyorsa *ayrılabilir*, aksi halde *dolanıktır*.
GHZ ailesi: $|\mathrm{GHZ}_{\theta,\varphi}\rangle=\cos\tfrac\theta2|0\cdots0\rangle+e^{i\varphi}\sin\tfrac\theta2|1\cdots1\rangle$; Bell durumları
$|\Phi^\pm\rangle=(|00\rangle\pm|11\rangle)/\sqrt2$, $|\Psi^\pm\rangle=(|01\rangle\pm|10\rangle)/\sqrt2$.

**Dolanıklık entropisi** (saf durum, bölünme $A|B$): $E=S(\rho_A)$, $\rho_A=\mathrm{Tr}_B|\psi\rangle\langle\psi|$. Maksimal dolanık tek qubitte $E=1$ bit.
**Negatiflik** $\mathcal N=(\lVert\rho^{T_A}\rVert_1-1)/2$; $\mathcal N>0 \Rightarrow$ dolanık (Peres–Horodecki). **Concurrence** (2 qubit, Wootters).

**Tanık 1 — çift korelasyonları.** Her ayrılabilir iki-qubit durumu için
$$\Sigma=|\langle XX\rangle|+|\langle YY\rangle|+|\langle ZZ\rangle|\le 1 ,$$
Bell durumlarında $\Sigma=3$.

**Tanık 2 — GHZ sadakati (parite salınımı).** $F=\langle\mathrm{GHZ}_\varphi|\rho|\mathrm{GHZ}_\varphi\rangle=\tfrac12\big[P(0^n)+P(1^n)\big]+|\rho_{0^n,1^n}|$.
Koherens, tüm qubitler $\sigma(\vartheta)=\cos\vartheta\,X+\sin\vartheta\,Y$ yönünde ölçülerek bulunur: $\langle\sigma(\vartheta)^{\otimes n}\rangle$ içinde
$|0^n\rangle\langle1^n|$ terimi $e^{\pm in\vartheta}$ frekansıyla salınır, diğer tümleyen çiftler daha düşük frekanslıdır. $\vartheta_k=(\varphi+k\pi)/n$ için
$$2|\rho_{0^n,1^n}|=\frac1n\sum_{k=0}^{n-1}(-1)^k\big\langle\sigma(\vartheta_k)^{\otimes n}\big\rangle .$$
$F>1/2$ ise durum *gerçek $n$-parçalı* dolanıktır (Gühne–Tóth tanığı).

**Sinyal-yok (no-signalling).** $\rho_B=\mathrm{Tr}_A\rho$ ve A'nın ölçüm seçimi B'nin marjinal dağılımını değiştirmez:
$\sum_a P(a,b\,|\,x,y)=P(b\,|\,y)$. Korelasyonlar vardır, fakat bilgi iletimi yoktur.
"""

    def hypothesis(self, cfg):
        return (
            "**H₁:** Hazırlanan çok-qubit durumun ölçüm korelasyonları hiçbir ayrılabilir (yerel olarak hazırlanmış) durumla açıklanamaz: "
            "Σ > 1 veya F_GHZ > 1/2 tanık eşiklerinden en az biri, 3 standart hatadan fazla aşılır.\n\n"
            "**H₂ (sinyal-yok):** q0'ın ölçüm bazını değiştirmek diğer qubitlerin marjinal dağılımını değiştirmez.\n\n"
            "**H₀:** Durum ayrılabilirdir (korelasyonlar ortak klasik nedenle açıklanabilir).\n\n"
            "Not: W durumu dolanıktır, ancak bu iki tanık onu yakalamayabilir — tanıklar yeterli fakat gerekli olmayan ölçütlerdir. "
            "Kuramsal ölçütler (entropi, negatiflik) Sonuç bölümünde ayrıca verilir."
        )

    def analyze(self, cfg, records):
        n = cfg.n_qubits
        rec = {r.meta["basis"]: r for r in records}
        shots = cfg.shots
        corr = {}
        for b in "XYZ":
            mat = np.zeros((n, n))
            th = np.zeros((n, n))
            for i in range(n):
                for j in range(n):
                    idx = [i] if i == j else [i, j]
                    mat[i, j] = M.parity_expectation(rec[b].counts, idx)
                    th[i, j] = M.parity_expectation(rec[b].theory, idx)
            corr[b] = (mat, th)
        e = {b: corr[b][0][0, 1] for b in "XYZ"}
        et = {b: corr[b][1][0, 1] for b in "XYZ"}
        sigma = sum(abs(v) for v in e.values())
        sigma_th = sum(abs(v) for v in et.values())
        sigma_se = math.sqrt(sum(M.expectation_se(v, shots) ** 2 for v in e.values()))

        pz = M.probabilities(rec["Z"].counts)
        p0 = pz.get("0" * n, 0.0)
        p1 = pz.get("1" * n, 0.0)
        par = [rec[f"P{k}"] for k in range(n)]
        coh = sum((-1) ** k * M.parity_expectation(r.counts) for k, r in enumerate(par)) / n  # = 2|ρ_{0ⁿ,1ⁿ}| (faz uyumlu)
        coh_th = sum((-1) ** k * M.parity_expectation(r.theory) for k, r in enumerate(par)) / n
        coh_se = math.sqrt(sum(M.expectation_se(M.parity_expectation(r.counts), shots) ** 2 for r in par)) / n
        F = 0.5 * (p0 + p1) + 0.5 * coh
        pzt = rec["Z"].theory
        F_th = 0.5 * (pzt.get("0" * n, 0) + pzt.get("1" * n, 0)) + 0.5 * coh_th
        F_se = 0.5 * math.sqrt(M.proportion_se(p0 + p1, shots) ** 2 + coh_se**2)

        # sinyal-yok testi: her q_j (j ≥ 1) marjinali, q0'ın Z ya da X ölçülmesine göre değişmemeli
        ns_rows, ns_z = [], []
        for j in range(1, n):
            a = M.marginal(M.probabilities(rec["Z"].counts), [j]).get("0", 0.0)
            b = M.marginal(M.probabilities(rec["NS"].counts), [j]).get("0", 0.0)
            pooled = (a + b) / 2
            se = math.sqrt(max(pooled * (1 - pooled), 1e-12) * 2 / shots)
            ns_rows.append({"qubit": j, "P(0) | q0:Z": a, "P(0) | q0:X": b, "fark": a - b, "z": (a - b) / se})
            ns_z.append(abs(a - b) / se)
        ns_tvd = max((abs(r["fark"]) for r in ns_rows), default=0.0)
        ns_zmax = max(ns_z, default=0.0)
        ns_tol = 3.5  # |z| eşiği (çoklu karşılaştırma için muhafazakâr)
        sv = target_statevector(cfg.state, n)
        theo = {
            "dolanıklık entropisi S(q0) [bit]": entanglement_entropy(sv, [0]),
            f"dolanıklık entropisi S(q0…q{n // 2 - 1}) [bit]": entanglement_entropy(sv, list(range(n // 2))),
            "negatiflik (q0 | geri kalan)": negativity(sv, [0]),
            "indirgenmiş saflık Tr(ρ_q0²)": purity(reduced(sv, [0])),
            "GHZ sadakati (teori, θ=π/2)": ghz_fidelity(sv, math.pi / 2, self._ghz_phase(cfg)),
        }
        if n == 2:
            theo["concurrence"] = concurrence(sv)
        else:
            theo["çift (q0,q1) negatifliği"] = negativity(reduced(sv, [0, 1]), [0])

        w1 = (sigma - 1) / sigma_se if sigma_se > 0 else (math.inf if sigma > 1 else -math.inf)
        w2 = (F - 0.5) / F_se if F_se > 0 else (math.inf if F > 0.5 else -math.inf)
        supported = bool(w1 > 3 or w2 > 3)
        metrics = {
            "⟨X0X1⟩": e["X"], "⟨Y0Y1⟩": e["Y"], "⟨Z0Z1⟩": e["Z"],
            "Σ = |XX|+|YY|+|ZZ| (deney)": sigma, "Σ (teori)": sigma_th, "Σ standart hata": sigma_se,
            "Σ tanığı: (Σ−1)/σ": w1,
            "GHZ koherensı 2|ρ(0ⁿ,1ⁿ)| (deney)": coh,
            "F_GHZ (deney)": F, "F_GHZ (teori)": F_th, "F standart hata": F_se,
            "GHZ tanığı: (F−½)/σ": w2,
            f"⟨Z^⊗{n}⟩ (deney)": M.parity_expectation(rec["Z"].counts),
            f"⟨X^⊗{n}⟩ (deney)": M.parity_expectation(rec["X"].counts),
            "sinyal-yok: en büyük marjinal fark": ns_tvd, "sinyal-yok: en büyük |z|": ns_zmax, "sinyal-yok |z| eşiği": ns_tol,
        }
        metrics.update({f"[kuramsal] {k}": v for k, v in theo.items()})

        tables = {}
        for b in "XYZ":
            mat, th = corr[b]
            tables[f"korelasyon_{b}{b}"] = [
                {"qubit": i, **{f"q{j}": float(mat[i, j]) for j in range(n)}} for i in range(n)
            ]
        tables["sinyal_yok_testi"] = ns_rows
        tables["korelasyon_matrisleri_teori"] = [
            {"baz": b, "i": i, "j": j, "deger": float(corr[b][1][i, j])} for b in "XYZ" for i in range(n) for j in range(n)
        ]

        inf = [f"Durum: {dirac_notation(sv.data, n)}."]
        if theo["dolanıklık entropisi S(q0) [bit]"] > 1e-6:
            inf.append(
                f"Bileşik sistem saf bir durumda olduğu halde q0 tek başına karışık bir durumdadır "
                f"(Tr ρ_q0² = {theo['indirgenmiş saflık Tr(ρ_q0²)']:.3f}). Bütünün tam tanımı parçaların tam tanımlarının toplamı değildir."
            )
        else:
            inf.append("Durum ayrılabilir (çarpım) durum: parçaların durumları bütünü tam olarak belirler.")
        inf.append(
            f"Σ = {sigma:.3f} ± {sigma_se:.3f} (ayrılabilir sınır 1); F_GHZ = {F:.3f} ± {F_se:.3f} (sınır 0.5)."
        )
        if n >= 3 and cfg.state.kind == "ghz":
            inf.append(
                "GHZ durumunda iki-qubitlik indirgenmiş durum ayrılabilirdir (Σ ≈ 1): dolanıklık çiftlerde değil, "
                "bütünün kendisinde 'yerleşiktir'. Bir qubitin kaybı tüm koherensi yok eder."
            )
        inf.append(
            f"Sinyal-yok testi: q0'ın ölçüm bazını değiştirmek diğer qubitlerin marjinal olasılıklarını en fazla {ns_tvd:.3f} "
            f"kadar değiştirdi (en büyük |z| = {ns_zmax:.2f}; eşik {ns_tol}). Korelasyon ≠ nedensel etki/iletişim."
        )
        if not cfg.noise.is_ideal:
            inf.append("Gürültü korelasyonları zayıflatır; tanık değerleri eşiğe yaklaştıkça dolanıklık kanıtı zayıflar.")
        ns_ok = ns_zmax <= ns_tol
        bloch = {"teori (indirgenmiş)": bloch_vectors(sv)}
        series = []
        dists = [Distribution(r.label, r.counts, r.theory) for r in records]
        return Analysis(
            metrics=metrics,
            distributions=dists,
            series=series,
            tables=tables,
            hypothesis=HypothesisOutcome(
                "Ölçülen korelasyonlar ayrılabilir durumlarla açıklanamaz; sinyal-yok ilkesi korunur.",
                "(Σ−1)/σ > 3 veya (F−½)/σ > 3; ayrıca sinyal-yok |z| ≤ 3.5",
                supported and ns_ok,
                f"(Σ−1)/σ = {fmt(w1, 2)}, (F−½)/σ = {fmt(w2, 2)}, sinyal-yok en büyük |z| = {ns_zmax:.2f}",
            ),
            summary=(
                f"{n} qubit. Σ = {sigma:.3f} (teori {sigma_th:.3f}), F_GHZ = {F:.3f} (teori {F_th:.3f}). "
                f"Kuramsal dolanıklık entropisi S(q0) = {theo['dolanıklık entropisi S(q0) [bit]']:.3f} bit."
            ),
            inferences=inf,
            bloch=bloch,
        )
