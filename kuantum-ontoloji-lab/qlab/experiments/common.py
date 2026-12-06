"""Deneyler arasında paylaşılan yardımcılar."""

from __future__ import annotations

import math
from collections.abc import Mapping

import numpy as np

from .. import measurement as M
from ..stats import chi_square_gof, hellinger_fidelity, total_variation_distance


def deg(x: float) -> str:
    return f"{math.degrees(x):.1f}°"


def fmt(x: float | None, nd: int = 4) -> str:
    if x is None:
        return "—"
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return str(x)
    return f"{x:.{nd}f}"


def gof_metrics(counts: Mapping[str, int], theory: Mapping[str, float] | None) -> dict:
    if not theory:
        return {}
    chi = chi_square_gof(counts, theory)
    return {
        "TVD (deney ↔ teori)": total_variation_distance(counts, theory),
        "Hellinger sadakati": hellinger_fidelity(counts, theory),
        "χ² istatistiği": chi["statistic"],
        "χ² serbestlik derecesi": chi["dof"],
        "χ² p-değeri": chi["p_value"],
    }


def phase_grid(points: int) -> np.ndarray:
    return np.linspace(0.0, 2 * math.pi, int(points))


def fit_cosine(phis, ys) -> tuple[float, float, float]:
    """y = a + b·cos(φ) + c·sin(φ) en küçük kareler; döner (a, genlik, faz kayması)."""
    phis = np.asarray(phis, float)
    A = np.column_stack([np.ones_like(phis), np.cos(phis), np.sin(phis)])
    a, b, c = np.linalg.lstsq(A, np.asarray(ys, float), rcond=None)[0]
    return float(a), float(math.hypot(b, c)), float(math.atan2(-c, b))


def visibility_from_fit(phis, ys) -> float:
    a, amp, _ = fit_cosine(phis, ys)
    return float(amp / a) if a > 1e-12 else 0.0


def p_zero(dist: Mapping[str, float], index: int) -> float:
    return M.marginal(dist, [index]).get("0", 0.0) / max(sum(dist.values()), 1e-300)


def conditional_p_zero(dist: Mapping[str, float], target: int, cond_index: int, cond_value: int) -> tuple[float, float]:
    """P(target=0 | cond=v) ve koşulun ağırlığı (sayım ya da olasılık)."""
    num = den = 0.0
    for k, v in dist.items():
        if M.bit(k, cond_index) == cond_value:
            den += v
            if M.bit(k, target) == 0:
                num += v
    return (num / den if den > 0 else float("nan")), den
