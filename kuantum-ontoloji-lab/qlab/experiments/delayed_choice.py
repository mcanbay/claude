"""Deney 7 — Gecikmeli seçim deneyinin (kuantum-kontrollü) devre modeli."""

from __future__ import annotations

import math

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from .. import measurement as M
from ..results import Analysis, Distribution, HypothesisOutcome, Series
from ..stats import chi_square_homogeneity
from .base import CircuitSpec, Experiment, ParamSpec
from .common import conditional_p_zero, deg, fit_cosine, p_zero, phase_grid


class DelayedChoiceExperiment(Experiment):
    id = "delayed_choice"
    title = "Gecikmeli Seçim Deneyi (Devre Modeli)"
    default_qubits = 2
    summary = "Wheeler gecikmeli seçim deneyinin kuantum-kontrollü ışın bölücü (Ionicioiu–Terno) devre modeli."
    min_qubits = 2
    params = (
        ParamSpec("phase", "Kol fazı φ (gösterilen tekil ölçüm)", "angle", math.pi / 2, 0.0, 2 * math.pi),
        ParamSpec("alpha", "Seçim qubiti açısı α (0: parçacık, π: dalga)", "angle", math.pi / 2, 0.0, math.pi),
        ParamSpec("mode", "Seçim türü", "choice", "quantum", choices=("quantum", "classical"),
                  choice_labels=("Kuantum (kontrollü-H, süperpozisyonda seçim)", "Klasik (ara ölçüm + koşullu H)")),
        ParamSpec("sweep_points", "Faz taraması nokta sayısı", "int", 13, 3, 41),
    )

    def _layout(self, cfg):
        return list(range(cfg.n_qubits - 1)), cfg.n_qubits - 1

    def _circuit(self, cfg, phi: float, order: str, measure: bool = True) -> QuantumCircuit:
        p = self.p(cfg)
        photons, anc = self._layout(cfg)
        n = cfg.n_qubits
        qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(n, "c")) if measure else QuantumCircuit(n)
        if order == "önce":
            qc.ry(p["alpha"], anc)  # seçim fotonlar girmeden yapılır
            if p["mode"] == "classical" and measure:
                qc.measure(anc, anc)
            qc.barrier()
        qc.h(photons)  # 1. ışın bölücü
        qc.p(phi, photons)  # faz
        qc.barrier()
        if order == "sonra":
            qc.ry(p["alpha"], anc)  # seçim fotonlar interferometre içindeyken yapılır
            if p["mode"] == "classical" and measure:
                qc.measure(anc, anc)
            qc.barrier()
        if p["mode"] == "classical" and measure:
            with qc.if_test((qc.clbits[anc], 1)):
                qc.h(photons)
        else:
            for ph in photons:
                qc.ch(anc, ph)  # kuantum-kontrollü 2. ışın bölücü
        if measure:
            qc.barrier()
            qc.measure(photons, photons)
            if p["mode"] == "quantum":
                qc.measure(anc, anc)
        return qc

    def representative_circuit(self, cfg):
        p = self.p(cfg)
        photons, anc = self._layout(cfg)
        qc = QuantumCircuit(cfg.n_qubits)
        qc.h(photons)
        qc.p(p["phase"], photons)
        qc.ry(p["alpha"], anc)
        for ph in photons:
            qc.ch(anc, ph)
        return qc

    def build(self, cfg):
        p = self.p(cfg)
        specs = [CircuitSpec(f"φ={deg(p['phase'])} | seçim sonra", self._circuit(cfg, p["phase"], "sonra"), meta={"phi": p["phase"], "order": "sonra"})]
        for i, phi in enumerate(phase_grid(p["sweep_points"])):
            for order in ("önce", "sonra"):
                specs.append(CircuitSpec(f"tarama_{i:02d}_{order}", self._circuit(cfg, float(phi), order), meta={"phi": float(phi), "order": order, "i": i}))
        return specs

    def mathematics(self, cfg):
        return r"""
**Wheeler'in sorusu.** Foton interferometreye girdikten *sonra* ikinci ışın bölücünün konup konmayacağına karar verilirse,
foton "dalga mı parçacık mı" olarak girmiştir?

**Kuantum-kontrollü ışın bölücü** (Ionicioiu–Terno 2011). Seçim qubiti $|a\rangle=\cos\tfrac\alpha2|0\rangle+\sin\tfrac\alpha2|1\rangle$
ikinci ışın bölücüyü kontrol eder (kontrollü-$H$). Fotonun faz sonrası durumu $|\psi_\varphi\rangle=(|0\rangle+e^{i\varphi}|1\rangle)/\sqrt2$ ise
$$|\Psi\rangle=\cos\tfrac\alpha2\,|\psi_\varphi\rangle|0\rangle_a+\sin\tfrac\alpha2\,H|\psi_\varphi\rangle|1\rangle_a
=\cos\tfrac\alpha2\,|\text{parçacık}\rangle|0\rangle+\sin\tfrac\alpha2\,|\text{dalga}\rangle|1\rangle .$$
- $a=0$ alt-topluluğu: $P(0)=\tfrac12$ (fazdan bağımsız; "parçacık", $V=0$)
- $a=1$ alt-topluluğu: $P(0)=\cos^2\tfrac\varphi2$ ("dalga", $V=1$)
- marjinal: $P(0)=\tfrac12\cos^2\tfrac\alpha2+\sin^2\tfrac\alpha2\cos^2\tfrac\varphi2$, görünürlük $V=\sin^2\tfrac\alpha2$.

**Zaman sıralaması.** Seçim qubitine etki eden $R_y(\alpha)$ ile fotona etki eden $H,P(\varphi)$ farklı qubitler üzerindedir ve
**sıra değiştirir** (komütatif): $[R_y^{(a)}(\alpha),\,P^{(f)}(\varphi)H^{(f)}]=0$. Dolayısıyla seçimin "önce" ya da "sonra" yapılması tüm
ölçüm istatistiklerini **özdeş** bırakır. Klasik kipte seçim ara ölçümle yapılır ve klasik koşullu $H$ uygulanır
(ertelenmiş ölçüm ilkesiyle kuantum kipin $a$'ya göre koşullu dağılımlarına eşdeğer).
"""

    def hypothesis(self, cfg):
        return (
            "**H₁ (zaman-sıralaması bağımsızlığı):** Seçimin fotonun interferometreye girmesinden önce ya da sonra yapılması, "
            "ölçüm istatistiklerini değiştirmez.\n\n"
            "**H₂:** Seçim qubitinin sonucuna göre ayrılan alt-topluluklar sırasıyla parçacık (V ≈ 0) ve dalga (V ≈ 1) davranışı gösterir.\n\n"
            "**H₀ (geriye-nedensel 'karar' modeli):** Foton girişte dalga/parçacık olmaya karar verir; geç seçim istatistikleri değiştirir.\n\n"
            "**Ölçüt:** Her faz noktasında önce/sonra sayımları için χ² homojenlik testi p ≥ 0.01/K (Bonferroni) ve "
            "V_dalga − V_parçacık ≥ ½·(V_dalga − V_parçacık)_teori (gürültüye dayanıklı nitel ölçüt)."
        )

    def analyze(self, cfg, records):
        p = self.p(cfg)
        photons, anc = self._layout(cfg)
        primary, sweep = records[0], records[1:]
        after = [r for r in sweep if r.meta["order"] == "sonra"]
        before = {r.meta["i"]: r for r in sweep if r.meta["order"] == "önce"}
        phis = [r.meta["phi"] for r in after]
        wave, wave_t, part, part_t, marg, marg_t = [], [], [], [], [], []
        pvals, rows = [], []
        for r in after:
            d = r.counts
            pw, _ = conditional_p_zero(d, photons[0], anc, 1)
            pp, _ = conditional_p_zero(d, photons[0], anc, 0)
            pwt, _ = conditional_p_zero(r.theory, photons[0], anc, 1)
            ppt, _ = conditional_p_zero(r.theory, photons[0], anc, 0)
            pm = p_zero(M.probabilities(d), photons[0])
            pmt = p_zero(r.theory, photons[0])
            wave.append(pw); wave_t.append(pwt); part.append(pp); part_t.append(ppt); marg.append(pm); marg_t.append(pmt)
            hom = chi_square_homogeneity(before[r.meta["i"]].counts, d)
            pvals.append(hom["p_value"])
            rows.append({"phi_rad": r.meta["phi"], "P0|a=1 (dalga)": pw, "P0|a=0 (parçacık)": pp, "P0 marjinal": pm,
                         "P0 marjinal teori": pmt, "önce/sonra χ² p": hom["p_value"]})

        def vis(ys):
            ys2 = [y for y in ys if not math.isnan(y)]
            if len(ys2) < 3:
                return float("nan")
            ph = [f for f, y in zip(phis, ys) if not math.isnan(y)]
            a, amp, _ = fit_cosine(ph, ys2)
            return amp / a if a > 0 else 0.0

        Vw, Vp, Vm = vis(wave), vis(part), vis(marg)
        Vw_t, Vp_t, Vm_t = vis(wave_t), vis(part_t), vis(marg_t)
        K = len(pvals)
        thr = 0.01 / max(K, 1)
        min_p = min(pvals) if pvals else 1.0
        order_ok = min_p >= thr
        alpha = p["alpha"]
        notes = []
        # Gürültüye dayanıklı nitel ölçüt: dalga alt-topluluğu, parçacık alt-topluluğundan belirgin biçimde daha
        # yüksek görünürlük göstermeli (kuramsal farkın en az yarısı).
        if math.isnan(Vw) or math.isnan(Vp):
            vis_ok = True
            notes.append("α uç değerde: alt-topluluklardan biri boş, yalnızca zaman-sıralaması bağımsızlığı test edildi.")
        else:
            vis_ok = (Vw - Vp) >= 0.5 * (Vw_t - Vp_t)
        supported = bool(order_ok and vis_ok)
        metrics = {
            "seçim türü": p["mode"],
            "α": alpha,
            "P(a=1) = sin²(α/2)": math.sin(alpha / 2) ** 2,
            "V dalga alt-topluluğu (deney)": Vw, "V dalga (teori)": Vw_t,
            "V parçacık alt-topluluğu (deney)": Vp, "V parçacık (teori)": Vp_t,
            "V marjinal (deney)": Vm, "V marjinal (teori) = sin²(α/2)": Vm_t,
            "önce/sonra en küçük χ² p": min_p, "Bonferroni eşiği": thr,
        }
        series = [
            Series("P(foton=0 | a=1) — dalga", phis, wave, wave_t, None, "faz φ [rad]", "olasılık", "gecikmeli"),
            Series("P(foton=0 | a=0) — parçacık", phis, part, part_t, None, "faz φ [rad]", "olasılık", "gecikmeli"),
            Series("P(foton=0) — marjinal", phis, marg, marg_t, None, "faz φ [rad]", "olasılık", "gecikmeli"),
            Series("önce/sonra χ² p-değeri", phis, pvals, None, None, "faz φ [rad]", "p", "sira"),
        ]
        inf = [
            f"Seçim fotondan önce ya da sonra yapıldığında istatistikler ayırt edilemiyor (en küçük χ² p = {min_p:.3g}, eşik {thr:.2g}). "
            "Devre modelinde bu, farklı qubitlere etki eden işlemlerin komütatif olmasının doğrudan sonucudur.",
            f"Seçim qubiti a=1 alt-topluluğunda girişim (V ≈ {Vw:.2f}), a=0 alt-topluluğunda girişimsizlik (V ≈ {Vp:.2f}) görülüyor.",
            f"Marjinal görünürlük V ≈ {Vm:.2f} (teori sin²(α/2) = {math.sin(alpha / 2) ** 2:.2f}): α ile 'dalga' ve 'parçacık' arasında sürekli bir geçiş elde edilir.",
            "Gözlenen şey geçmişin değiştirilmesi değil, verinin seçim qubitinin sonucuna göre alt-topluluklara ayrılmasıdır. "
            "'Dalga' ve 'parçacık', fotonun kendi başına sahip olduğu özellikler olarak değil, tüm deney düzeneğine göreli "
            "istatistiksel örüntüler olarak tanımlanır.",
        ]
        if p["mode"] == "classical":
            inf.append("Klasik kipte seçim ara ölçümle sabitlenir; gerçek donanımda bu, dinamik devre (ara ölçüm + ileri besleme) desteği gerektirir.")
        inf += notes
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(primary.label, primary.counts, primary.theory)],
            series=series,
            tables={"faz_taramasi": rows},
            hypothesis=HypothesisOutcome(
                "Seçimin zamanlaması istatistikleri değiştirmez; alt-topluluklar dalga/parçacık davranışı gösterir.",
                f"tüm χ² p ≥ {thr:.2g} ve V_dalga − V_parçacık ≥ ½·teori",
                supported,
                f"min p = {min_p:.3g}; V_dalga = {Vw:.3f} (teori {Vw_t:.3f}), V_parçacık = {Vp:.3f} (teori {Vp_t:.3f})",
            ),
            summary=f"{len(after)} faz noktası × 2 zaman sıralaması koşturuldu ({p['mode']} seçim, α = {deg(alpha)}). "
            f"V_dalga = {Vw:.3f}, V_parçacık = {Vp:.3f}, V_marjinal = {Vm:.3f}.",
            inferences=inf,
        )
