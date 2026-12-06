"""Olasılık dağılımlarını karşılaştırmak için istatistiksel araçlar."""

from __future__ import annotations

import math
from collections.abc import Mapping

import numpy as np
from scipy import stats as sps


def _normalize(d: Mapping[str, float]) -> dict[str, float]:
    s = float(sum(d.values()))
    return {k: float(v) / s for k, v in d.items()} if s > 0 else {}


def total_variation_distance(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    """TVD = ½ Σ |p(x) − q(x)|  ∈ [0, 1]. Girdiler sayım ya da olasılık olabilir."""
    p, q = _normalize(p), _normalize(q)
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def hellinger_fidelity(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    """(Σ √(p q))²  ∈ [0, 1]; 1 = özdeş dağılımlar."""
    p, q = _normalize(p), _normalize(q)
    bc = sum(math.sqrt(p.get(k, 0.0) * q.get(k, 0.0)) for k in set(p) | set(q))
    return bc**2


def kl_divergence(p: Mapping[str, float], q: Mapping[str, float], eps: float = 1e-9) -> float:
    """D_KL(p‖q) bit cinsinden; sıfır olasılıklar eps ile yumuşatılır."""
    p, q = _normalize(p), _normalize(q)
    keys = sorted(set(p) | set(q))
    pv = np.array([p.get(k, 0.0) for k in keys]) + eps
    qv = np.array([q.get(k, 0.0) for k in keys]) + eps
    pv, qv = pv / pv.sum(), qv / qv.sum()
    return float(np.sum(pv * np.log2(pv / qv)))


def chi_square_gof(counts: Mapping[str, int], probs: Mapping[str, float], min_expected: float = 5.0) -> dict:
    """Uyum iyiliği χ² testi. Beklenen sayısı küçük hücreler birleştirilir.

    Dönüş: {'statistic', 'dof', 'p_value'}; test uygulanamazsa p_value=None.
    """
    n = int(sum(counts.values()))
    probs = _normalize(probs)
    keys = sorted(set(counts) | set(probs), key=lambda k: -probs.get(k, 0.0))
    obs, exp = [], []
    acc_o = acc_e = 0.0
    for k in keys:
        o, e = counts.get(k, 0), probs.get(k, 0.0) * n
        if e >= min_expected:
            obs.append(o)
            exp.append(e)
        else:
            acc_o += o
            acc_e += e
    if acc_e > 0 or acc_o > 0:
        if acc_e < 1e-12 and acc_o > 0:
            # Teoride imkânsız olan sonuç gözlendi: model kesin olarak reddedilir.
            return {"statistic": math.inf, "dof": max(len(obs), 1), "p_value": 0.0}
        if exp and acc_e < min_expected:
            obs[-1] += acc_o
            exp[-1] += acc_e
        else:
            obs.append(acc_o)
            exp.append(acc_e)
    if len(obs) < 2:
        return {"statistic": 0.0, "dof": 0, "p_value": None}
    stat, pval = sps.chisquare(np.array(obs, float), np.array(exp, float) * (sum(obs) / sum(exp)))
    return {"statistic": float(stat), "dof": len(obs) - 1, "p_value": float(pval)}


def chi_square_homogeneity(a: Mapping[str, int], b: Mapping[str, int]) -> dict:
    """İki sayım kümesinin aynı dağılımdan gelip gelmediğinin χ² testi."""
    keys = sorted(k for k in set(a) | set(b) if a.get(k, 0) + b.get(k, 0) > 0)
    if len(keys) < 2:
        return {"statistic": 0.0, "dof": 0, "p_value": 1.0}
    table = np.array([[a.get(k, 0) for k in keys], [b.get(k, 0) for k in keys]], dtype=float)
    stat, pval, dof, _ = sps.chi2_contingency(table, correction=False)
    return {"statistic": float(stat), "dof": int(dof), "p_value": float(pval)}


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def rmse(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.sqrt(np.mean((a - b) ** 2))) if a.size else 0.0


def expected_tvd_noise(n_outcomes: int, shots: int) -> float:
    """Sonlu örneklemden beklenen TVD ölçeği ≈ ½·√(2K/(πN)) (K: sonuç sayısı)."""
    if shots <= 0:
        return 1.0
    return 0.5 * math.sqrt(2 * max(n_outcomes, 1) / (math.pi * shots))
