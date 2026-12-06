"""Deney 5 — Bell eşitsizliği: CHSH (2 qubit) ve Mermin (n ≥ 3 qubit)."""

from __future__ import annotations

import itertools
import math

import numpy as np

from .. import measurement as M
from ..config import ConfigError, StateSpec
from ..results import Analysis, Distribution, HypothesisOutcome, Series
from ..states import preparation_circuit
from .base import CircuitSpec, Experiment, ParamSpec
from .common import fmt


def mermin_terms(n: int) -> list[tuple[str, int]]:
    """Re ∏(X_k + iY_k) açılımı: (Pauli dizisi q0…q_{n-1}, katsayı ±1); Y sayısı çift."""
    terms = []
    for k in range(0, n + 1, 2):
        sign = (-1) ** (k // 2)
        for ys in itertools.combinations(range(n), k):
            terms.append(("".join("Y" if q in ys else "X" for q in range(n)), sign))
    return terms


def mermin_lhv_bound(n: int) -> float:
    return 2 ** (n / 2) if n % 2 == 0 else 2 ** ((n - 1) / 2)


class BellExperiment(Experiment):
    id = "bell"
    title = "Bell Eşitsizliği"
    default_qubits = 2
    summary = "CHSH (n=2) ve Mermin (n≥3) eşitsizlikleriyle yerel gizli değişken modellerinin sınanması."
    min_qubits = 2
    uses_state = True
    default_state = StateSpec(kind="ghz", theta=math.pi / 2, phi=0.0)
    params = (
        ParamSpec("a", "Alice ayarı a", "angle", 0.0, -math.pi, math.pi),
        ParamSpec("a_prime", "Alice ayarı a′", "angle", math.pi / 2, -math.pi, math.pi),
        ParamSpec("b", "Bob ayarı b", "angle", math.pi / 4, -math.pi, math.pi),
        ParamSpec("b_prime", "Bob ayarı b′", "angle", 3 * math.pi / 4, -math.pi, math.pi),
    )

    def extra_validate(self, cfg):
        if cfg.n_qubits > 2 and len(mermin_terms(cfg.n_qubits)) > 512:
            raise ConfigError("Mermin terim sayısı çok büyük.")

    def representative_circuit(self, cfg):
        return preparation_circuit(cfg.state, cfg.n_qubits)

    def _settings(self, cfg):
        p = self.p(cfg)
        return [("a", "b", p["a"], p["b"], +1), ("a", "b′", p["a"], p["b_prime"], -1),
                ("a′", "b", p["a_prime"], p["b"], +1), ("a′", "b′", p["a_prime"], p["b_prime"], +1)]

    def build(self, cfg):
        n = cfg.n_qubits
        prep = preparation_circuit(cfg.state, n)
        specs = []
        if n == 2:
            # ölçüm yönleri XZ düzleminde: σ(α) = cos α Z + sin α X  → (θ=α, φ=0)
            for la, lb, x, y, sign in self._settings(cfg):
                qc = M.measured_circuit(prep, [(x, 0.0), (y, 0.0)])
                specs.append(CircuitSpec(f"E({la},{lb})", qc, meta={"sign": sign, "x": x, "y": y}))
        else:
            dirs = {"X": (math.pi / 2, 0.0), "Y": (math.pi / 2, math.pi / 2)}
            for pauli, sign in mermin_terms(n):
                qc = M.measured_circuit(prep, [dirs[c] for c in pauli])
                # etiket: q_{n-1}…q0 sırasıyla
                specs.append(CircuitSpec(f"⟨{pauli[::-1]}⟩", qc, meta={"sign": sign, "pauli": pauli}))
        return specs

    def mathematics(self, cfg):
        return r"""
**Yerel gizli değişken (YGD) modeli.** Her ölçüm sonucu, ortak bir gizli değişken $\lambda$ ve *yalnızca yerel* ayar tarafından belirlenir:
$A(a,\lambda),B(b,\lambda)\in\{\pm1\}$, $E(a,b)=\int\rho(\lambda)A(a,\lambda)B(b,\lambda)\,d\lambda$.

**CHSH eşitsizliği** (n = 2):
$$S=E(a,b)-E(a,b')+E(a',b)+E(a',b'),\qquad |S|_{\text{YGD}}\le 2,\qquad |S|_{\text{KM}}\le 2\sqrt2\ \text{(Tsirelson)} .$$
XZ düzleminde $\sigma(\alpha)=\cos\alpha\,Z+\sin\alpha\,X$ ölçümleri ve $|\Phi^+\rangle$ için $E(a,b)=\cos(a-b)$;
$a=0,\;a'=\pi/2,\;b=\pi/4,\;b'=3\pi/4$ ayarlarıyla $S=2\sqrt2\approx2.828$.
Simetrik ayarlar $a=0,a'=2\chi,b=\chi,b'=3\chi$ için $S(\chi)=3\cos\chi-\cos3\chi$.

**Mermin eşitsizliği** (n ≥ 3):
$$\mathcal M_n=\mathrm{Re}\prod_{k=1}^{n}(X_k+iY_k)=\sum_{\text{çift sayıda }Y}(-1)^{\#Y/2}\,\sigma^{(1)}\cdots\sigma^{(n)} ,$$
$|\langle\mathcal M_n\rangle|_{\text{YGD}}\le 2^{n/2}$ (n çift) veya $2^{(n-1)/2}$ (n tek), GHZ durumu için $\langle\mathcal M_n\rangle_{\text{KM}}=2^{n-1}$ —
ihlal oranı qubit sayısıyla üstel büyür.

**İstatistik.** Her korelasyon $E$ için standart hata $\sqrt{(1-E^2)/N}$; $\sigma_S=\sqrt{\sum\sigma_E^2}$.
İhlalin anlamlılığı $(|S|-2)/\sigma_S$ ile ölçülür.

**Önemli sınırlama.** Bu, ihlalin *kuantum öngörüsünü* gösteren bir devre deneyidir. Gerçek bir Bell testi ölçümlerin
uzay-benzeri ayrık yapılmasını, ayarların rastgele seçilmesini ve dedeksiyon açığının kapatılmasını gerektirir.
"""

    def hypothesis(self, cfg):
        n = cfg.n_qubits
        bound = 2.0 if n == 2 else mermin_lhv_bound(n)
        name = "CHSH S" if n == 2 else f"Mermin ⟨M_{n}⟩"
        return (
            f"**H₁:** Hazırlanan dolanık durumda {name} değeri yerel gizli değişken sınırı {bound:g}'yi aşar.\n\n"
            f"**H₀ (yerel realizm):** |{name}| ≤ {bound:g}.\n\n"
            "**Ölçüt:** (|değer| − sınır)/σ > 3 (3 standart hatadan büyük ihlal) ise H₀ reddedilir ve H₁ desteklenir."
        )

    def analyze(self, cfg, records):
        n = cfg.n_qubits
        rows = []
        value = value_th = var = 0.0
        for r in records:
            e = M.parity_expectation(r.counts)
            et = M.parity_expectation(r.theory)
            se = M.expectation_se(e, r.shots)
            sign = r.meta["sign"]
            value += sign * e
            value_th += sign * et
            var += se * se
            rows.append({"terim": r.label, "katsayı": sign, "E_deney": e, "E_teori": et, "standart_hata": se})
        sigma = math.sqrt(var)
        if n == 2:
            bound, qmax, name = 2.0, 2 * math.sqrt(2), "S (CHSH)"
        else:
            bound, qmax, name = mermin_lhv_bound(n), 2 ** (n - 1), f"⟨M_{n}⟩ (Mermin)"
        z = (abs(value) - bound) / sigma if sigma > 0 else (math.inf if abs(value) > bound else -math.inf)
        supported = bool(z > 3)
        metrics = {
            f"{name} — deney": value,
            f"{name} — teori": value_th,
            "standart hata σ": sigma,
            "yerel gizli değişken sınırı": bound,
            "kuantum maksimumu": qmax,
            "ihlal anlamlılığı (|değer|−sınır)/σ": z,
            "ihlal oranı |değer|/sınır": abs(value) / bound,
            "ayar sayısı": len(records),
        }
        series = []
        if n == 2:
            chis = np.linspace(0, math.pi, 91)
            series.append(Series("S(χ) = 3cos χ − cos 3χ (|Φ⁺⟩)", list(chis), None, list(3 * np.cos(chis) - np.cos(3 * chis)), None, "χ [rad]", "S", "chsh"))
            series.append(Series("YGD sınırı +2", [0, math.pi], None, [2, 2], None, "χ [rad]", "S", "chsh"))
            series.append(Series("YGD sınırı −2", [0, math.pi], None, [-2, -2], None, "χ [rad]", "S", "chsh"))
            series.append(Series("Tsirelson 2√2", [0, math.pi], None, [qmax, qmax], None, "χ [rad]", "S", "chsh"))
            # kritik görünürlük
            metrics["ihlal için kritik görünürlük 2/|S_teori|"] = 2 / abs(value_th) if abs(value_th) > 1e-9 else math.inf
        inf = [
            f"Ölçülen {name} = {value:.4f} ± {sigma:.4f}; yerel gizli değişken sınırı {bound:g}, kuantum öngörüsü {value_th:.4f}.",
        ]
        if supported:
            inf.append(
                "Sonuç, ölçüm sonuçlarının ölçümden önce var olan ve yalnızca yerel ayara bağlı değerlerle (yerel realizm) "
                "açıklanamayacağını gösterir. Hangi varsayımın (yerellik, ölçüm bağımsızlığı, sonuçların belirliliği) "
                "terk edileceği deneyle değil yorumla belirlenir."
            )
        else:
            inf.append(
                "İhlal anlamlı değil. Nedenler: ayrılabilir/az dolanık durum, uygun olmayan ölçüm açıları, gürültü ya da "
                "yetersiz ölçüm sayısı."
            )
        if n == 2:
            inf.append(
                f"Depolarizasyon görünürlüğü v ile S → v·S; ihlal için v > {2 / max(abs(value_th), 1e-9):.3f} gerekir."
            )
        else:
            inf.append(f"Mermin ihlali n ile üstel büyür: kuantum/YGD oranı {qmax / bound:.2f} (n = {n}).")
        inf.append(
            "Bu bir simülasyon/devre deneyidir: yerellik ve özgür-seçim açıkları kapatılmamıştır. Gerçek donanımda bile "
            "qubitler aynı çip üzerindedir; bu nedenle sonuç kuantum öngörülerinin doğrulanmasıdır, kesin bir Bell testi değildir."
        )
        return Analysis(
            metrics=metrics,
            distributions=[Distribution(r.label, r.counts, r.theory) for r in records[:16]],
            series=series,
            tables={"korelasyonlar": rows},
            hypothesis=HypothesisOutcome(
                f"|{name}| yerel gizli değişken sınırı {bound:g}'yi aşar.",
                "(|değer| − sınır)/σ > 3",
                supported,
                f"{name} = {value:.4f} ± {sigma:.4f}, anlamlılık = {fmt(z, 2)}σ",
            ),
            summary=f"{name} = {value:.4f} ± {sigma:.4f} (YGD sınırı {bound:g}, teori {value_th:.4f}). Ayarlar: "
            + ", ".join(f"{r.label}" for r in records[:6])
            + (" …" if len(records) > 6 else ""),
            inferences=inf,
        )
