"""Deney kaydı."""

from __future__ import annotations

from .base import CircuitSpec, Experiment, ParamSpec
from .bell import BellExperiment
from .decoherence import DecoherenceExperiment
from .delayed_choice import DelayedChoiceExperiment
from .entanglement import EntanglementExperiment
from .interference import InterferenceExperiment
from .pure_vs_mixed import PureVsMixedExperiment
from .superposition import SuperpositionExperiment
from .zeno import ZenoExperiment

EXPERIMENTS: dict[str, Experiment] = {
    e.id: e
    for e in (
        SuperpositionExperiment(),
        InterferenceExperiment(),
        PureVsMixedExperiment(),
        EntanglementExperiment(),
        BellExperiment(),
        DecoherenceExperiment(),
        DelayedChoiceExperiment(),
        ZenoExperiment(),
    )
}


def get_experiment(experiment_id: str) -> Experiment:
    try:
        return EXPERIMENTS[experiment_id]
    except KeyError as exc:
        raise KeyError(f"Bilinmeyen deney: {experiment_id!r}. Mevcut: {sorted(EXPERIMENTS)}") from exc


def register_experiment(exp: Experiment) -> None:
    """Yeni deney modülü eklemek için genişletme noktası."""
    EXPERIMENTS[exp.id] = exp


__all__ = ["EXPERIMENTS", "CircuitSpec", "Experiment", "ParamSpec", "get_experiment", "register_experiment"]
