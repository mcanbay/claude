"""Deney 2 — Kuantum girişimi (Mach–Zehnder devre modeli) ve yol bilgisi."""

from __future__ import annotations

import math

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from .. import measurement as M
from ..config import ConfigError
from ..results import Analysis, Distribution, HypothesisOutcome, Series
from .base import CircuitSpec, Experiment, ParamSpec
from .common import deg, fit_cosine, gof_metrics, p_zero, phase_grid


class InterferenceExperiment(Experiment):
    id = "interference"
    title = "Kuantum Girişimi"
    summary = "Mach–Zehnder interferometresi: H · P(φ) · H, isteğe bağlı yol-bilgisi dedektörü."
    params = (
        ParamSpec("phase", "Göreli faz φ (gösterilen tekil ölçüm)", "angle", math.pi / 3, 0.0, 2 * math.pi),
        ParamSpec("which_path", "Yol-bilgisi dedektörü (son qubit işaretleyici)", "bool", False),
        ParamSpec("marker_strength", "Dedektör bağlaşım açısı θ_d", "angle", math.pi, 0.0, math.pi,
                  help="θ_d = 0: bilgi yok, θ_d = π: tam yol bilgisi."),
        ParamSpec("sweep_points", "Faz taraması nokta sayısı", "int", 17, 3, 61),
    )

    def extra_validate(self, cfg):
        if self.p(cfg)["which_path"] and cfg.n_qubits < 2:
            raise ConfigError("Yol-bilgisi dedektörü için en az 2 qubit gerekir.")

    def _layout(self, cfg):
        p = self.p(cfg)
        if p["which_path"]:
            return list(range(cfg.n_qubits - 1)), cfg.n_qubits - 1
        return list(range(cfg.n_qubits)), None

    def _circuit(self, cfg, phi: float, measure: bool = True) -> QuantumCircuit:
        p = self.p(cfg)
        arms, marker = self._layout(cfg)
        n = cfg.n_qubits
        qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(n, "c")) if measure else QuantumCircuit(n)
        qc.h(arms)  # 1. ışın bölücü
        if marker is not None:
            qc.cry(p["marker_strength"], arms[0], marker)  # yol işaretleme
        qc.p(phi, arms)  # kol fazı
        qc.h(arms)  # 2. ışın bölücü
        if measure:
            qc.barrier()
            qc.measure(range(n), range(n))
        return qc

    def representative_circuit(self, cfg):
        qc = QuantumCircuit(cfg.n_qubits)
        arms, marker = self._layout(cfg)
        qc.h(arms)
        if marker is not None:
            qc.cry(self.p(cfg)["marker_strength"], arms[0], marker)
        qc.p(self.p(cfg)["phase"], arms)
        return qc  # interferometre içindeki (ikinci ışın bölücüden önceki) durum

    def build(self, cfg):
        p = self.p(cfg)
        specs = [CircuitSpec(f"φ={deg(p['phase'])}", self._circuit(cfg, p["phase"]), meta={"phi": p["phase"], "primary": True})]
        for i, phi in enumerate(phase_grid(p["sweep_points"])):
            specs.append(CircuitSpec(f"tarama_{i:02d}", self._circuit(cfg, float(phi)), meta={"phi": float(phi)}))
        return specs

    def mathematics(self, cfg):
        return r"""
**Devre modeli.** Işın bölücü Hadamard kapısıdır, $H|0\rangle = (|0\rangle+|1\rangle)/\sqrt2$ — iki "yol".
Bir kola faz $P(\varphi)=\mathrm{diag}(1,e^{i\varphi})$ eklenir, ikinci ışın bölücü yolları yeniden birleştirir:
$$H\,P(\varphi)\,H\,|0\rangle = e^{i\varphi/2}\Big(\cos\tfrac{\varphi}{2}|0\rangle - i\sin\tfrac{\varphi}{2}|1\rangle\Big),
\qquad P(0)=\cos^2\tfrac{\varphi}{2}=\tfrac12(1+\cos\varphi).$$
Olasılık genliklerin toplanmasından gelir: $P(0)=|\tfrac12+\tfrac12e^{i\varphi}|^2$; klasik olasılıkların toplamı ($\tfrac12$) girişim terimini içermez.

**Yol bilgisi.** İşaretleyici qubit, kontrollü $R_y(\theta_d)$ ile yol bilgisini kaydeder:
$$\tfrac{1}{\sqrt2}\big(|0\rangle|m_0\rangle + e^{i\varphi}|1\rangle|m_1\rangle\big),\quad |m_0\rangle=|0\rangle,\;|m_1\rangle=\cos\tfrac{\theta_d}{2}|0\rangle+\sin\tfrac{\theta_d}{2}|1\rangle .$$
Sonuçta $P(0)=\tfrac12\big(1+V\cos\varphi\big)$, görünürlük $V=|\langle m_0|m_1\rangle|=|\cos\tfrac{\theta_d}{2}|$.

**Tamamlayıcılık (Englert–Greenberger–Yasin).** Ayırt edilebilirlik $D=|\sin\tfrac{\theta_d}{2}|$ için
$$D^2+V^2\le 1$$
(saf durumlarda eşitlik). $n$ paralel interferometrede $P(0\ldots0)=\cos^{2n}(\varphi/2)$.

**Görünürlük kestirimi.** Taramadan $P(\varphi)=a+b\cos\varphi+c\sin\varphi$ en küçük kareler uydurması ile $V=\sqrt{b^2+c^2}/a$.
"""

    def hypothesis(self, cfg):
        p = self.p(cfg)
        V = abs(math.cos(p["marker_strength"] / 2)) if p["which_path"] else 1.0
        return (
            "**H₁:** Tek bir sistemin ölçüm olasılığı, iki yolun genliklerinin toplamıyla belirlenir ve faza "
            f"$P(0)=\\tfrac12(1+V\\cos\\varphi)$ biçiminde bağlıdır; beklenen görünürlük V = {V:.3f}.\n\n"
            "**H₂ (tamamlayıcılık):** Yol bilgisi bir işaretleyiciye kaydedildikçe görünürlük azalır ve $D^2+V^2\\le1$ sağlanır.\n\n"
            "**H₀:** Sistem iki yoldan birini klasik olasılıkla izler; $P(0)=1/2$, faza bağlılık yoktur (V = 0).\n\n"
            "**Ölçüt:** Uydurulan görünürlüğün teoriden sapması |V_deney − V_teori| ≤ 0.05 + 3/√N."
        )

    def analyze(self, cfg, records):
        p = self.p(cfg)
        arms, marker = self._layout(cfg)
        primary = records[0]
        sweep = records[1:]
        phis = [r.meta["phi"] for r in sweep]
        y = [p_zero(M.probabilities(r.counts), arms[0]) for r in sweep]
        yt = [p_zero(r.theory, arms[0]) for r in sweep]
        yerr = [M.proportion_se(v, r.shots) for v, r in zip(y, sweep)]
        a, amp, shift = fit_cosine(phis, y)
        v_exp = amp / a if a > 0 else 0.0
        at, ampt, _ = fit_cosine(phis, yt)
        v_th = ampt / at if at > 0 else 0.0
        D = abs(math.sin(p["marker_strength"] / 2)) if marker is not None else 0.0
        series = [Series("P(q0 = 0)", phis, y, yt, yerr, "faz φ [rad]", "olasılık", "girişim")]
        if len(arms) > 1:
            ya = [M.prob_all_zero(r.counts, arms) for r in sweep]
            yat = [M.prob_all_zero(r.theory, arms) for r in sweep]
            series.append(Series(f"P(tüm {len(arms)} kol = 0)", phis, ya, yat, None, "faz φ [rad]", "olasılık", "girişim"))
        tol = 0.05 + 3 / math.sqrt(cfg.shots)
        supported = abs(v_exp - v_th) <= tol
        metrics = {
            "görünürlük V (deney)": v_exp,
            "görünürlük V (teori)": v_th,
            "|V_deney − V_teori|": abs(v_exp - v_th),
            "tolerans": tol,
            "ayırt edilebilirlik D (teori)": D,
            "D² + V²_deney": D * D + v_exp * v_exp,
            "uydurma: ortalama a": a,
            "uydurma: faz kayması [rad]": shift,
        }
        metrics.update({f"[φ={deg(p['phase'])}] {k}": v for k, v in gof_metrics(primary.counts, primary.theory).items()})
        table = [
            {"phi_rad": f, "P0_deney": a_, "P0_teori": b_, "standart_hata": e_}
            for f, a_, b_, e_ in zip(phis, y, yt, yerr)
        ]
        inf = [
            f"P(0) faza bağlı olarak {min(y):.3f} ile {max(y):.3f} arasında salınıyor; klasik 'ya bu yol ya şu yol' "
            "modeli bu salınımı üretemez (sabit 1/2 verir).",
            "Girişim, olasılıkların değil genliklerin toplanmasından doğar: $|\\psi_1+\\psi_2|^2 \\ne |\\psi_1|^2+|\\psi_2|^2$.",
        ]
        if marker is not None:
            inf.append(
                f"Yol bilgisi kaydedildiğinde (θ_d = {deg(p['marker_strength'])}) görünürlük V ≈ {v_exp:.3f}'e düşer; "
                f"D² + V² = {D * D + v_exp * v_exp:.3f} (≤ 1 beklenir). Girişim kaybı fiziksel bir 'darbe' değil, yolların "
                "işaretleyiciyle dolanması (ortogonal işaretleyici durumları) sonucudur."
            )
        else:
            inf.append("Yol bilgisi kaydedilmediğinde ideal görünürlük 1'dir; gözlenen düşüş yalnızca gürültü ve örnekleme kaynaklıdır.")
        if not cfg.noise.is_ideal:
            inf.append("Gürültü (özellikle depolarizasyon/faz sönümü) görünürlüğü azaltır: kanal, yollar arası faz ilişkisini kısmen siler.")
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(primary.label, primary.counts, primary.theory)],
            series=series,
            tables={"faz_taramasi": table},
            hypothesis=HypothesisOutcome(
                "Görünürlük V, yol bilgisiyle V = |cos(θ_d/2)| ilişkisine göre belirlenir.",
                f"|V_deney − V_teori| ≤ {tol:.3f}",
                supported,
                f"V_deney = {v_exp:.4f}, V_teori = {v_th:.4f}",
            ),
            summary=(
                f"{len(sweep)} faz değerinde tarama yapıldı. Uydurulan görünürlük V = {v_exp:.3f} "
                f"(teori {v_th:.3f}). Yol-bilgisi dedektörü: {'açık' if marker is not None else 'kapalı'}."
            ),
            inferences=inf,
        )
