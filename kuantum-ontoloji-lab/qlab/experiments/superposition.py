"""Deney 1 — Süperpozisyon ve ölçüm (Born kuralı)."""

from __future__ import annotations

import math

from .. import measurement as M
from ..analysis import bloch_vectors
from ..config import BasisSpec, StateSpec
from ..results import Analysis, Distribution, HypothesisOutcome
from ..states import dirac_notation, preparation_circuit, target_statevector
from .base import CircuitSpec, Experiment, ParamSpec
from .common import fmt, gof_metrics

ALPHA = 0.01


class SuperpositionExperiment(Experiment):
    id = "superposition"
    title = "Süperpozisyon ve Ölçüm"
    summary = "Born kuralı: hazırlanan durumun seçilen bazdaki ölçüm istatistiği."
    uses_state = True
    uses_basis = True
    default_state = StateSpec(kind="product", theta=math.pi / 2, phi=0.0)
    params = (
        ParamSpec("tomography", "Pauli tomografisi (X, Y, Z ölçümleriyle Bloch vektörü kestirimi)", "bool", True),
    )

    def representative_circuit(self, cfg):
        return preparation_circuit(cfg.state, cfg.n_qubits)

    def build(self, cfg):
        prep = preparation_circuit(cfg.state, cfg.n_qubits)
        specs = [CircuitSpec("ölçüm", M.measured_circuit(prep, cfg.basis), meta={"basis": cfg.basis.label()})]
        if self.p(cfg)["tomography"]:
            for b in "XYZ":
                specs.append(CircuitSpec(f"tomografi_{b}", M.measured_circuit(prep, BasisSpec(b)), meta={"basis": b}))
        return specs

    def mathematics(self, cfg):
        return r"""
**Durum.** Tek qubitlik genel saf durum, Bloch küresi açılarıyla
$$|\psi\rangle = \alpha|0\rangle + \beta|1\rangle = \cos\tfrac{\theta}{2}\,|0\rangle + e^{i\varphi}\sin\tfrac{\theta}{2}\,|1\rangle ,\qquad |\alpha|^2+|\beta|^2=1 .$$
$n$ qubit için durum $2^n$ boyutlu Hilbert uzayında $|\psi\rangle=\sum_{b} c_b |b\rangle$ biçimindedir.

**Ölçüm (Born kuralı).** $\hat n(\theta_m,\varphi_m)$ yönündeki ölçüm, özdurumları
$\{|{+}\hat n\rangle, |{-}\hat n\rangle\}$ olan projektörlerle tanımlanır:
$$P(k) = \langle\psi|\Pi_k|\psi\rangle = |\langle k_{\hat n}|\psi\rangle|^2 .$$
Devrede bu, ölçümden önce $U^\dagger = R_y(-\theta_m)\,P(-\varphi_m)$ uygulayıp $Z$ bazında ölçerek gerçekleştirilir.

**Göreli faz.** $\varphi$, $Z$ ölçümünde görünmez ($P(0)=\cos^2\frac{\theta}{2}$), fakat $X$ ölçümünde
$P(+)=\tfrac12(1+\sin\theta\cos\varphi)$ olarak ortaya çıkar. Küresel faz ise hiçbir ölçümde görünmez.

**Bloch vektörü.** $\vec r = (\langle X\rangle,\langle Y\rangle,\langle Z\rangle)$, $\rho=\tfrac12(I+\vec r\cdot\vec\sigma)$;
saf durumda $|\vec r|=1$, karışık durumda $|\vec r|<1$. Çok-qubit durumda her qubitin indirgenmiş
yoğunluk matrisi $\rho_q=\mathrm{Tr}_{\bar q}\,\rho$ kullanılır.

**İstatistik.** $N$ ölçümde göreli frekanslar $f_k\to P(k)$; sapma ölçeği $\sqrt{P(1-P)/N}$.
Uyum, $\chi^2$ uyum-iyiliği testi ve toplam varyasyon uzaklığı (TVD) ile değerlendirilir.
"""

    def hypothesis(self, cfg):
        return (
            "**H₁ (Born kuralı):** Tek tek ölçüm sonuçları öngörülemez olsa da, "
            f"{cfg.shots} tekrarda gözlenen göreli frekanslar $|\\langle k|\\psi\\rangle|^2$ olasılıklarıyla uyumludur.\n\n"
            "**H₀ (sıfır hipotezi):** Gözlenen frekanslar Born dağılımından gelmez.\n\n"
            f"**Ölçüt:** χ² uyum-iyiliği testinde p ≥ {ALPHA} ise H₀ reddedilemez ve H₁ desteklenir. "
            "Gürültü eklendiğinde (özellikle yüksek ölçüm sayısında) uyumun bozulması beklenir."
        )

    def analyze(self, cfg, records):
        main = records[0]
        metrics = {"ölçüm bazı": cfg.basis.label(), "ölçüm sayısı": main.shots}
        metrics.update(gof_metrics(main.counts, main.theory))
        dist = M.probabilities(main.counts)
        metrics["Shannon entropisi (deney) [bit]"] = M.shannon_entropy(dist)
        metrics["Shannon entropisi (teori) [bit]"] = M.shannon_entropy(main.theory or {})

        sv = target_statevector(cfg.state, cfg.n_qubits)
        th_bloch = bloch_vectors(sv)
        bloch = {"teori": th_bloch}
        table = []
        tomo = {r.label.split("_")[1]: r for r in records if r.label.startswith("tomografi_")}
        exp_bloch = []
        for q in range(cfg.n_qubits):
            row = {"qubit": q, "x_teori": th_bloch[q][0], "y_teori": th_bloch[q][1], "z_teori": th_bloch[q][2]}
            if tomo:
                vec = tuple(M.parity_expectation(tomo[a].counts, [q]) for a in "XYZ")
                exp_bloch.append(vec)
                row.update({"x_deney": vec[0], "y_deney": vec[1], "z_deney": vec[2], "|r|_deney": math.sqrt(sum(v * v for v in vec))})
            row["|r|_teori"] = math.sqrt(sum(v * v for v in th_bloch[q]))
            pm = M.marginal(dist, [q]).get("0", 0.0)
            pt = M.marginal(main.theory or {}, [q]).get("0", 0.0)
            row.update({"P(q=0)_deney": pm, "P(q=0)_teori": pt, "standart_hata": M.proportion_se(pm, main.shots)})
            table.append(row)
        if exp_bloch:
            bloch["deney (tomografi)"] = exp_bloch

        pval = metrics.get("χ² p-değeri")
        theory = main.theory or {}
        support_size = sum(1 for v in theory.values() if v > 1e-12)
        if support_size <= 1:
            # deterministik öngörü: teoride imkânsız sonuç gözlenmemeli
            observed = {k for k, v in main.counts.items() if v > 0}
            allowed = {k for k, v in theory.items() if v > 1e-12}
            bad = sum(v for k, v in main.counts.items() if k not in allowed)
            supported = observed <= allowed
            method = "deterministik öngörü"
            evidence = f"Teori tek bir sonuç öngörüyor; öngörü dışı sonuç sayısı = {bad}/{main.shots}."
        elif pval is not None and support_size <= main.shots / 5:
            supported = bool(pval >= ALPHA)
            method = "tam dağılım χ²"
            evidence = (
                f"χ² = {fmt(metrics.get('χ² istatistiği'), 3)}, sd = {metrics.get('χ² serbestlik derecesi')}, "
                f"p = {fmt(pval, 4)}; TVD = {fmt(metrics.get('TVD (deney ↔ teori)'))}"
            )
        else:
            # Seyrek dağılım (2^n sonuç ≳ ölçüm sayısı): qubit marjinalleri üzerinde Bonferroni düzeltmeli χ².
            from ..stats import chi_square_gof

            pvals = []
            for q in range(cfg.n_qubits):
                mc = M.marginal(main.counts, [q])
                mt = M.marginal(theory, [q])
                r = chi_square_gof({k: int(v) for k, v in mc.items()}, mt)
                if r["p_value"] is not None:
                    pvals.append(r["p_value"])
            thr = ALPHA / max(len(pvals), 1)
            pmin = min(pvals) if pvals else None
            supported = None if pmin is None else bool(pmin >= thr)
            method = "qubit marjinalleri χ² (Bonferroni)"
            metrics["marjinal χ² en küçük p"] = pmin
            evidence = (
                f"{support_size} olası sonuç, {main.shots} ölçüm: tam dağılım seyrek. Qubit marjinal testleri: "
                f"en küçük p = {fmt(pmin, 4)} (eşik {thr:.2g})."
            )
        metrics["uyum testi yöntemi"] = method

        det = support_size <= 1
        inf = [
            f"Hazırlanan durum: {dirac_notation(sv.data, cfg.n_qubits)}.",
            "Tek bir ölçüm sonucu durum vektöründen önceden kestirilemez; ancak çok sayıda tekrarın "
            f"frekansları Born olasılıklarına yakınsar (TVD = {fmt(metrics.get('TVD (deney ↔ teori)'))}, "
            f"beklenen örnekleme ölçeği ~{fmt(1 / math.sqrt(main.shots), 3)}).",
        ]
        if det:
            inf.append("Durum seçilen bazın bir özdurumu: sonuç kesin (olasılık 1). Belirsizlik durumun değil, durum-baz ilişkisinin özelliğidir.")
        else:
            inf.append("Durum seçilen bazın özdurumu değil: aynı hazırlık farklı bazlarda farklı istatistikler verir (tamamlayıcılık).")
        if abs(math.sin(cfg.state.theta)) > 1e-6 and cfg.state.kind == "product":
            inf.append(
                "Göreli faz φ yalnızca Z-dışı bazlarda gözlenebilir: Z ölçümü |α|², |β|²'yi verirken "
                "X/Y ölçümleri φ'ye duyarlıdır. Tomografi tablosundaki x, y bileşenleri bunu gösterir."
            )
        if exp_bloch:
            r_mean = sum(math.sqrt(sum(v * v for v in b)) for b in exp_bloch) / len(exp_bloch)
            inf.append(
                f"Tomografiyle kestirilen ortalama Bloch vektör uzunluğu |r| ≈ {r_mean:.3f}. "
                "Tek qubitlik çarpım saf durumlarda 1'e yakın olmalı; <1 değerler gürültüyü ya da dolanıklığı "
                "(indirgenmiş durumun karışık olmasını) gösterir."
            )
        if not cfg.noise.is_ideal:
            inf.append(f"Gürültü modeli ({cfg.noise.model}, seviye {cfg.noise.level}) dağılımı Born öngörüsünden saptırır.")
        summary = (
            f"{cfg.n_qubits} qubitlik durum {cfg.basis.label()} bazında {main.shots} kez ölçüldü. "
            f"Deney–teori TVD = {fmt(metrics.get('TVD (deney ↔ teori)'))}, Hellinger sadakati = "
            f"{fmt(metrics.get('Hellinger sadakati'))}, χ² p = {fmt(pval)}."
        )
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(f"{cfg.basis.label()} bazında ölçüm", main.counts, main.theory)]
            + [Distribution(r.label, r.counts, r.theory) for r in records[1:]],
            tables={"qubit_bazında": table},
            hypothesis=HypothesisOutcome(
                "Ölçüm frekansları Born kuralı olasılıklarına uyar.",
                f"{method}: p ≥ {ALPHA} (çoklu testte Bonferroni)",
                supported,
                evidence,
            ),
            summary=summary,
            inferences=inf,
            bloch=bloch,
        )
