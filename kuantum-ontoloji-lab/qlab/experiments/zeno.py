"""Deney 8 — Kuantum Zeno etkisi: sık ölçümle sürülen geçişin bastırılması."""

from __future__ import annotations

import math

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

from .. import measurement as M
from ..config import ConfigError
from ..results import Analysis, Distribution, HypothesisOutcome, Series, StateSnapshot
from ..stats import rmse
from .base import CircuitSpec, Experiment, ParamSpec
from .common import deg

MAX_MID = 40


def survival_theory(theta: float, n_meas: int) -> float:
    """Her kontrolde |0⟩ bulunma olasılığı P_N = cos^{2N}(Θ/2N)."""
    return math.cos(theta / (2 * n_meas)) ** (2 * n_meas)


def final_p0_theory(theta: float, n_meas: int) -> float:
    """Seçici olmayan ölçümlerden sonra P(son=0) = (1 + cos^N(Θ/N))/2."""
    return 0.5 * (1 + math.cos(theta / n_meas) ** n_meas)


class ZenoExperiment(Experiment):
    id = "zeno"
    title = "Kuantum Zeno Etkisi"
    default_qubits = 3
    summary = "Rabi sürüşü sırasında N kez tekrarlanan ölçümün geçişi bastırması."
    params = (
        ParamSpec("theta", "Toplam sürüş açısı Θ", "angle", math.pi, 0.0, 2 * math.pi),
        ParamSpec("n_measurements", "Ölçüm sayısı N (en büyük)", "int", 10, 1, MAX_MID),
        ParamSpec("mode", "Ölçüm gerçekleştirme biçimi", "choice", "mid_circuit", choices=("mid_circuit", "ancilla"),
                  choice_labels=("Ara-devre projektif ölçüm", "Yardımcı qubit (CNOT kaydı, ertelenmiş ölçüm)")),
    )

    def extra_validate(self, cfg):
        p = self.p(cfg)
        if p["mode"] == "ancilla" and p["n_measurements"] > cfg.n_qubits:
            raise ConfigError(
                f"Yardımcı-qubit kipinde N ≤ qubit sayısı olmalıdır (N−1 yardımcı + 1 sistem). Şu an N = {p['n_measurements']}, n = {cfg.n_qubits}."
            )

    def _circuit(self, cfg, N: int) -> QuantumCircuit:
        p = self.p(cfg)
        step = p["theta"] / N
        if p["mode"] == "mid_circuit":
            qc = QuantumCircuit(QuantumRegister(cfg.n_qubits, "q"), ClassicalRegister(N, "c"))
            for k in range(N):
                qc.rx(step, 0)
                qc.measure(0, k)
            return qc
        n = cfg.n_qubits
        qc = QuantumCircuit(QuantumRegister(n, "q"), ClassicalRegister(N, "c"))
        for k in range(N):
            qc.rx(step, 0)
            if k < N - 1:
                qc.cx(0, k + 1)  # sistemin durumu yardımcı qubite kaydedilir (ölçüm etkileşimi)
        qc.barrier()
        qc.measure(0, 0)
        for k in range(1, N):
            qc.measure(k, k)
        return qc

    def build(self, cfg):
        p = self.p(cfg)
        specs = []
        for N in range(1, p["n_measurements"] + 1):
            compute = p["mode"] == "ancilla" or N <= 10
            specs.append(CircuitSpec(f"N={N}", self._circuit(cfg, N), compute_theory=compute, meta={"N": N}))
        return specs

    def snapshots(self, cfg, backend):
        p = self.p(cfg)
        N = p["n_measurements"]
        z = math.cos(p["theta"] / N) ** N
        rho = 0.5 * np.array([[1 + z, 0], [0, 1 - z]], dtype=complex)
        out = [StateSnapshot(f"sistem qubiti, N={N} seçici olmayan ölçüm sonrası", rho, None)]
        free = np.array([math.cos(p["theta"] / 2), -1j * math.sin(p["theta"] / 2)])
        out.append(StateSnapshot("sistem qubiti, ölçümsüz serbest evrim", np.outer(free, free.conj()), free))
        return out

    def mathematics(self, cfg):
        return r"""
**Sürüş.** Sistem $|0\rangle$'dan başlar ve $R_x(\Theta)=e^{-i\Theta X/2}$ ile döndürülür; ölçümsüz $P(0)=\cos^2(\Theta/2)$ — $\Theta=\pi$ için tam geçiş $|0\rangle\to|1\rangle$.

**Sık ölçüm.** Döndürme $N$ eşit adıma bölünür ve her adımdan sonra $Z$ ölçülür. Her adımda $|0\rangle$'da kalma olasılığı $\cos^2(\Theta/2N)$ olduğundan
$$P_N=\Big[\cos^2\!\Big(\frac{\Theta}{2N}\Big)\Big]^{N}\;\xrightarrow[N\to\infty]{}\;1-\frac{\Theta^2}{4N}+\ldots\to 1 .$$
Kısa zaman davranışı kuadratiktir: $1-P(\delta t)\propto\delta t^2$; ölçümler bu kuadratik başlangıcı sürekli "sıfırlar".

**Seçici olmayan durum.** Sonuçlara bakılmadan, her ölçüm Bloch vektörünün $x,y$ bileşenlerini siler:
$z_N=\cos^N(\Theta/N)$, $P(\text{son}=0)=\tfrac12\big(1+\cos^N(\Theta/N)\big)$.

**Ölçümün devre gerçekleştirmesi.**
- *Ara-devre ölçüm:* gerçek projektif ölçüm (dinamik devre desteği gerektirir).
- *Yardımcı qubit:* $\mathrm{CNOT}(s\to a_k)$ sistemin $Z$ değerini bir kayıt qubitine yazar; yardımcılar sonda ölçülür
(ertelenmiş ölçüm ilkesi). Zeno etkisi için "bir gözlemcinin bakması" değil, **bilginin çevreye/kayda yazılması** yeterlidir.
"""

    def hypothesis(self, cfg):
        p = self.p(cfg)
        N = p["n_measurements"]
        return (
            f"**H₁:** Ölçüm sayısı N arttıkça sistemin her kontrolde |0⟩ bulunma olasılığı artar ve P_N = cos^(2N)(Θ/2N) izler "
            f"(Θ = {deg(p['theta'])}, N = {N} için teori {survival_theory(p['theta'], N):.3f}).\n\n"
            "**H₀:** Ölçümler dinamiği etkilemez; hayatta kalma N'den bağımsızdır (cos²(Θ/2)).\n\n"
            "**Ölçüt:** P_Nmaks − P_1 > 3σ ve RMSE(P_deney, P_teori) ≤ 0.05 + 3/√shots. (Gürültü yüksekse çok sayıda ölçüm hata biriktirir.)"
        )

    def analyze(self, cfg, records):
        p = self.p(cfg)
        th = p["theta"]
        Ns = [r.meta["N"] for r in records]
        surv = [M.prob_all_zero(r.counts, range(N)) for r, N in zip(records, Ns)]
        surv_t = [survival_theory(th, N) for N in Ns]
        err = [M.proportion_se(s, r.shots) for s, r in zip(surv, records)]
        final = [M.marginal(M.probabilities(r.counts), [N - 1 if p["mode"] == "mid_circuit" else 0]).get("0", 0.0) for r, N in zip(records, Ns)]
        final_t = [final_p0_theory(th, N) for N in Ns]
        Nd = np.arange(1, 201)
        series = [
            Series("hayatta kalma P_N (her kontrolde |0⟩)", Ns, surv, surv_t, err, "ölçüm sayısı N", "olasılık", "zeno"),
            Series("son ölçümde P(0) (seçici olmayan)", Ns, final, final_t, None, "ölçüm sayısı N", "olasılık", "zeno"),
            Series("teori P_N, N → 200", list(Nd), None, [survival_theory(th, int(N)) for N in Nd], None, "N", "olasılık", "limit"),
        ]
        delta = surv[-1] - surv[0]
        dsig = math.sqrt(err[0] ** 2 + err[-1] ** 2)
        e = rmse(surv, surv_t)
        tol = 0.05 + 3 / math.sqrt(cfg.shots)
        testable = abs(surv_t[-1] - surv_t[0]) > 3 * dsig and len(Ns) > 1
        supported = bool(delta > 3 * dsig and e <= tol) if testable else None
        metrics = {
            "Θ": th,
            "N_maks": Ns[-1],
            "P_1 (deney)": surv[0], "P_1 (teori) = cos²(Θ/2)": surv_t[0],
            "P_Nmaks (deney)": surv[-1], "P_Nmaks (teori)": surv_t[-1],
            "artış P_Nmaks − P_1": delta, "artış standart hatası": dsig,
            "RMSE(deney, teori)": e, "tolerans": tol,
            "ölçüm biçimi": p["mode"],
        }
        rows = [{"N": N, "P_N_deney": s, "P_N_teori": st, "standart_hata": se, "P_son0_deney": f, "P_son0_teori": ft}
                for N, s, st, se, f, ft in zip(Ns, surv, surv_t, err, final, final_t)]
        inf = [
            f"Θ = {deg(th)} sürüşte tek ölçümle hayatta kalma {surv[0]:.3f} iken N = {Ns[-1]} ölçümle {surv[-1]:.3f} oldu (teori {surv_t[-1]:.3f}).",
            "Sık ölçüm, sürülen geçişi bastırır: kuantum evriminin kısa-zaman davranışı kuadratik olduğundan, sık 'sıfırlama' net geçişi O(1/N) ile azaltır.",
        ]
        if p["mode"] == "ancilla":
            inf.append(
                "Yardımcı-qubit kipinde hiçbir ara 'gözlem' yapılmadı; yalnızca sistem bilgisinin kayıt qubitlerine (CNOT ile) yazılması aynı etkiyi üretti. "
                "Etkiyi doğuran, bilincin değil, bilginin fiziksel olarak kaydedilmesidir."
            )
        if not cfg.noise.is_ideal:
            inf.append("Gürültülü durumda her ek ölçüm/kapı hata ekler; bu nedenle büyük N'de hayatta kalma teorik eğrinin altına düşebilir.")
        if supported is None:
            inf.append("Bu yapılandırmada (ör. Θ çok küçük veya N=1) teorik artış örnekleme hatasından küçük: hipotez test edilemez.")
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(r.label, r.counts, r.theory) for r in records[:: max(1, len(records) // 4)]],
            series=series,
            tables={"zeno": rows},
            hypothesis=HypothesisOutcome(
                "Sık ölçüm sürülen geçişi bastırır: P_N = cos^(2N)(Θ/2N).",
                f"P_Nmaks − P_1 > 3σ ve RMSE ≤ {tol:.3f}",
                supported,
                f"artış = {delta:.4f} (3σ = {3 * dsig:.4f}), RMSE = {e:.4f}",
            ),
            summary=f"N = 1…{Ns[-1]} için hayatta kalma ölçüldü ({p['mode']}). P_1 = {surv[0]:.3f} → P_{Ns[-1]} = {surv[-1]:.3f}.",
            inferences=inf,
        )
