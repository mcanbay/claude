"""Felsefi değerlendirme modülü — fiziksel deney sonuçlarından kesin olarak ayrıdır."""

from .concepts import CONCEPTS, DISCLAIMER, EPISTEMIC_STATUSES, INTERPRETATIONS, prompts_for
from .notes import NOTE_KIND, NoteError, NoteStore, PhilosophicalNote, PhysicalReference, reference_from_result

__all__ = [
    "CONCEPTS",
    "DISCLAIMER",
    "EPISTEMIC_STATUSES",
    "INTERPRETATIONS",
    "NOTE_KIND",
    "NoteError",
    "NoteStore",
    "PhilosophicalNote",
    "PhysicalReference",
    "prompts_for",
    "reference_from_result",
]
