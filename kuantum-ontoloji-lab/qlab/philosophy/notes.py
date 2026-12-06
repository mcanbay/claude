"""Felsefi araştırma notları deposu.

Tasarım ilkeleri (fizik ↔ felsefe ayrımı):
1. Notlar AYRI bir dosyada (varsayılan data/philosophy_notes.json) saklanır; deney sonuç
   dosyalarına asla yazılmaz.
2. Bir not, bir deney koşusuna yalnızca `run_id` ve salt-okunur bir 'fiziksel referans'
   anlık görüntüsü (hipotez kararı + seçili metriklerin kopyası) ile bağlanır.
   Not içeriği hiçbir koşulda deney sonucunu değiştiremez.
3. Her not bir epistemik statü ve yorum çerçevesi taşır; dışa aktarımlarda başlıkta
   'FELSEFİ YORUM — fiziksel sonuç değildir' ibaresi bulunur.
"""

from __future__ import annotations

import csv
import io
import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .concepts import CONCEPTS, DISCLAIMER, EPISTEMIC_STATUSES, INTERPRETATIONS

NOTE_KIND = "FELSEFİ YORUM — fiziksel sonuç değildir"


class NoteError(ValueError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class PhysicalReference:
    """Deney sonucunun salt-okunur alıntısı (kopya). Notun kendisi değildir."""

    run_id: str
    experiment_id: str
    config_fingerprint: str
    hypothesis_verdict: str
    hypothesis_evidence: str
    key_metrics: dict[str, Any]
    backend: str


@dataclass
class PhilosophicalNote:
    title: str
    body: str
    concepts: list[str]
    epistemic_status: str = "kavramsal analiz"
    interpretation: str = "yorumdan bağımsız"
    experiment_id: str | None = None
    physical_reference: PhysicalReference | None = None
    references: list[str] = field(default_factory=list)
    counterarguments: str = ""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    kind: str = NOTE_KIND

    def validate(self) -> None:
        if not self.title.strip():
            raise NoteError("Not başlığı boş olamaz.")
        if not self.body.strip():
            raise NoteError("Not metni boş olamaz.")
        if not self.concepts:
            raise NoteError("En az bir kavram seçilmelidir.")
        bad = [c for c in self.concepts if c not in CONCEPTS]
        if bad:
            raise NoteError(f"Bilinmeyen kavram(lar): {bad}")
        if self.epistemic_status not in EPISTEMIC_STATUSES:
            raise NoteError(f"Epistemik statü şunlardan biri olmalı: {EPISTEMIC_STATUSES}")
        if self.interpretation not in INTERPRETATIONS:
            raise NoteError(f"Yorum çerçevesi şunlardan biri olmalı: {INTERPRETATIONS}")
        if self.kind != NOTE_KIND:
            raise NoteError("Not türü değiştirilemez.")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "PhilosophicalNote":
        d = dict(d)
        ref = d.pop("physical_reference", None)
        note = cls(**d)
        note.physical_reference = PhysicalReference(**ref) if ref else None
        return note


def reference_from_result(result, metric_keys: list[str] | None = None, max_metrics: int = 8) -> PhysicalReference:
    """Bir ExperimentResult'tan salt-okunur alıntı üretir (derin kopya; sonuç değiştirilmez)."""
    import copy

    metrics = result.metrics
    keys = metric_keys or [k for k, v in metrics.items() if isinstance(v, (int, float)) and not isinstance(v, bool)][:max_metrics]
    h = result.analysis.hypothesis
    return PhysicalReference(
        run_id=result.run_id,
        experiment_id=result.experiment_id,
        config_fingerprint=result.config.fingerprint(),
        hypothesis_verdict=h.verdict if h else "",
        hypothesis_evidence=h.evidence if h else "",
        key_metrics=copy.deepcopy({k: metrics[k] for k in keys if k in metrics}),
        backend=str(result.backend.get("name")),
    )


class NoteStore:
    """JSON dosyasına dayalı not deposu."""

    def __init__(self, path: str | Path = "data/philosophy_notes.json"):
        self.path = Path(path)
        self._notes: dict[str, PhilosophicalNote] = {}
        self.load()

    # --- kalıcılık -----------------------------------------------------
    def load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8") or "{}")
            self._notes = {n["id"]: PhilosophicalNote.from_dict(n) for n in data.get("notes", [])}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"kind": NOTE_KIND, "disclaimer": DISCLAIMER, "notes": [n.to_dict() for n in self.list()]}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    # --- CRUD ----------------------------------------------------------
    def add(self, note: PhilosophicalNote) -> PhilosophicalNote:
        note.validate()
        self._notes[note.id] = note
        self.save()
        return note

    def get(self, note_id: str) -> PhilosophicalNote:
        try:
            return self._notes[note_id]
        except KeyError as exc:
            raise NoteError(f"Not bulunamadı: {note_id}") from exc

    def update(self, note_id: str, **changes: Any) -> PhilosophicalNote:
        note = self.get(note_id)
        forbidden = {"id", "created_at", "kind", "physical_reference"} & set(changes)
        if forbidden:
            raise NoteError(f"Bu alanlar değiştirilemez: {sorted(forbidden)}")
        data = note.to_dict()
        data.update(changes)
        data["updated_at"] = _now()
        new = PhilosophicalNote.from_dict(data)
        new.validate()
        self._notes[note_id] = new
        self.save()
        return new

    def delete(self, note_id: str) -> None:
        self.get(note_id)
        del self._notes[note_id]
        self.save()

    def list(self, concept: str | None = None, experiment_id: str | None = None) -> list[PhilosophicalNote]:
        notes = sorted(self._notes.values(), key=lambda n: n.created_at)
        if concept:
            notes = [n for n in notes if concept in n.concepts]
        if experiment_id:
            notes = [n for n in notes if n.experiment_id == experiment_id]
        return notes

    def __len__(self) -> int:
        return len(self._notes)

    # --- dışa aktarım -------------------------------------------------
    def export_json(self) -> str:
        return json.dumps({"kind": NOTE_KIND, "disclaimer": DISCLAIMER, "notes": [n.to_dict() for n in self.list()]}, ensure_ascii=False, indent=2)

    def export_csv(self) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["id", "tür", "başlık", "kavramlar", "epistemik_statü", "yorum_çerçevesi", "deney", "run_id", "oluşturma", "metin", "karşı_argümanlar", "kaynaklar"])
        for n in self.list():
            w.writerow([n.id, n.kind, n.title, ";".join(n.concepts), n.epistemic_status, n.interpretation, n.experiment_id or "",
                        n.physical_reference.run_id if n.physical_reference else "", n.created_at, n.body, n.counterarguments, " | ".join(n.references)])
        return buf.getvalue()

    def export_markdown(self) -> str:
        lines = ["# Felsefi Araştırma Notları", "", f"> **{NOTE_KIND}.** {DISCLAIMER}", ""]
        for n in self.list():
            lines += [f"## {n.title}", "",
                      f"- **Kavramlar:** {', '.join(CONCEPTS[c].name for c in n.concepts)}",
                      f"- **Epistemik statü:** {n.epistemic_status} · **Yorum çerçevesi:** {n.interpretation}",
                      f"- **Tarih:** {n.created_at}"]
            if n.physical_reference:
                r = n.physical_reference
                lines += ["", "**Atıf yapılan fiziksel sonuç (salt-okunur alıntı):**",
                          f"`{r.experiment_id}` koşusu `{r.run_id}` ({r.backend}) — hipotez: **{r.hypothesis_verdict}**; {r.hypothesis_evidence}"]
            lines += ["", "**Yorum:**", "", n.body, ""]
            if n.counterarguments:
                lines += ["**Karşı argümanlar / sınırlılıklar:**", "", n.counterarguments, ""]
            if n.references:
                lines += ["**Kaynaklar:**", ""] + [f"- {r}" for r in n.references] + [""]
        return "\n".join(lines)
