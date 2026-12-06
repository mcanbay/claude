"""Simülatör ↔ gerçek donanım (veya herhangi iki arka uç) sonuç karşılaştırması."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Any

from .results import ExperimentResult
from .stats import chi_square_homogeneity, hellinger_fidelity, kl_divergence, total_variation_distance


@dataclass
class CircuitComparison:
    label: str
    tvd: float
    hellinger_fidelity: float
    kl_divergence_bits: float
    homogeneity_p: float
    tvd_a_theory: float | None = None
    tvd_b_theory: float | None = None


@dataclass
class ComparisonReport:
    experiment_id: str
    backend_a: str
    backend_b: str
    config_fingerprint_a: str
    config_fingerprint_b: str
    circuits: list[CircuitComparison]
    metric_deltas: list[dict[str, Any]] = field(default_factory=list)
    verdict_a: str = ""
    verdict_b: str = ""

    @property
    def mean_tvd(self) -> float:
        return sum(c.tvd for c in self.circuits) / len(self.circuits) if self.circuits else float("nan")

    @property
    def mean_hellinger(self) -> float:
        return sum(c.hellinger_fidelity for c in self.circuits) / len(self.circuits) if self.circuits else float("nan")

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["mean_tvd"] = self.mean_tvd
        d["mean_hellinger_fidelity"] = self.mean_hellinger
        return d

    def summary(self) -> str:
        return (
            f"{self.backend_a} ↔ {self.backend_b}: {len(self.circuits)} devrede ortalama TVD = {self.mean_tvd:.4f}, "
            f"ortalama Hellinger sadakati = {self.mean_hellinger:.4f}. Hipotez kararı: {self.verdict_a} / {self.verdict_b}."
        )


def compare_counts(a: dict[str, int], b: dict[str, int]) -> dict[str, float]:
    return {
        "tvd": total_variation_distance(a, b),
        "hellinger_fidelity": hellinger_fidelity(a, b),
        "kl_divergence_bits": kl_divergence(a, b),
        "homogeneity_p": chi_square_homogeneity(a, b)["p_value"],
    }


def compare_results(a: ExperimentResult, b: ExperimentResult, strict: bool = False) -> ComparisonReport:
    """İki koşuyu devre etiketine göre eşleştirerek karşılaştırır.

    strict=True ise parametre parmak izleri (arka uç hariç) aynı olmalıdır.
    """
    if a.experiment_id != b.experiment_id:
        raise ValueError("Farklı deneyler karşılaştırılamaz.")
    if strict:
        fa = _fingerprint_without_noise(a)
        fb = _fingerprint_without_noise(b)
        if fa != fb:
            raise ValueError("Deney parametreleri farklı; karşılaştırma tekrarlanabilir değil.")
    b_map = {r.label: r for r in b.records}
    rows = []
    for ra in a.records:
        rb = b_map.get(ra.label)
        if rb is None or not ra.counts or not rb.counts:
            continue
        m = compare_counts(ra.counts, rb.counts)
        rows.append(
            CircuitComparison(
                label=ra.label,
                tvd=m["tvd"],
                hellinger_fidelity=m["hellinger_fidelity"],
                kl_divergence_bits=m["kl_divergence_bits"],
                homogeneity_p=m["homogeneity_p"],
                tvd_a_theory=total_variation_distance(ra.counts, ra.theory) if ra.theory else None,
                tvd_b_theory=total_variation_distance(rb.counts, rb.theory) if rb.theory else None,
            )
        )
    deltas = []
    for k, va in a.metrics.items():
        vb = b.metrics.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
            diff = vb - va if all(map(math.isfinite, (va, vb))) else float("nan")
            deltas.append({"metrik": k, a.backend["name"]: va, b.backend["name"]: vb, "fark (B − A)": diff})
    return ComparisonReport(
        experiment_id=a.experiment_id,
        backend_a=a.backend["name"],
        backend_b=b.backend["name"],
        config_fingerprint_a=a.config.fingerprint(),
        config_fingerprint_b=b.config.fingerprint(),
        circuits=rows,
        metric_deltas=deltas,
        verdict_a=a.analysis.hypothesis.verdict if a.analysis.hypothesis else "",
        verdict_b=b.analysis.hypothesis.verdict if b.analysis.hypothesis else "",
    )


def _fingerprint_without_noise(r: ExperimentResult) -> str:
    from dataclasses import replace

    from .config import NoiseSpec

    return replace(r.config, noise=NoiseSpec()).fingerprint()
