"""CSV / JSON dışa aktarımı ve akademik tekrarlanabilirlik manifestosu.

Bir koşu klasörü şunları içerir:
    config.json      → yeniden koşturmak için tam parametreler (+ parmak izi)
    result.json      → tüm sonuçlar, metrikler, hipotez kararı, yazılım sürümleri, QASM
    counts.csv       → devre × sonuç × sayım × teorik olasılık (düzenli/tidy biçim)
    metrics.csv      → metrik adı / değer
    series.csv       → tarama eğrileri (x, y, y_teori, hata)
    table_<ad>.csv   → deneye özgü tablolar
Felsefi notlar bu dosyalara YAZILMAZ (ayrı depo: philosophy_notes.json).
"""

from __future__ import annotations

import csv
import io
import json
import math
import platform
import sys
import zipfile
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

from .config import ExperimentConfig
from .results import ExperimentResult

SCHEMA_VERSION = "qlab-result/1.0"
PACKAGES = ("qlab", "qiskit", "qiskit-aer", "qiskit-ibm-runtime", "numpy", "scipy", "qutip", "streamlit", "plotly", "matplotlib")
MAX_DM_QUBITS = 5


def software_versions() -> dict[str, str]:
    out = {"python": sys.version.split()[0], "platform": platform.platform()}
    for pkg in PACKAGES:
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            if pkg == "qlab":
                from . import __version__

                out[pkg] = __version__
    return out


def _clean(x: Any) -> Any:
    """JSON-uyumlu değer: numpy türleri, karmaşık sayılar, NaN/inf."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, np.ndarray):
        return _clean(x.tolist())
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (np.floating, float)):
        x = float(x)
        return x if math.isfinite(x) else str(x)
    if isinstance(x, (complex, np.complexfloating)):
        return {"re": float(np.real(x)), "im": float(np.imag(x))}
    return x


def circuit_qasm(circuit) -> str | None:
    """Taşınabilir OpenQASM 3 metni (temel kapılara açılmış)."""
    if circuit is None:
        return None
    try:
        from qiskit import qasm3, transpile

        flat = transpile(circuit, basis_gates=["rz", "sx", "x", "cx", "measure", "delay", "reset", "if_else"], optimization_level=0)
        return qasm3.dumps(flat)
    except Exception:
        try:
            from qiskit import qasm2

            return qasm2.dumps(circuit)
        except Exception:
            return None


def _complex_matrix(m: np.ndarray) -> dict[str, list]:
    return {"real": np.real(m).round(10).tolist(), "imag": np.imag(m).round(10).tolist()}


def result_to_dict(result: ExperimentResult, include_circuits: bool = True) -> dict[str, Any]:
    cfg = result.config
    an = result.analysis
    d: dict[str, Any] = {
        "schema": SCHEMA_VERSION,
        "run_id": result.run_id,
        "created_at": result.created_at,
        "duration_s": result.duration_s,
        "experiment": {"id": result.experiment_id, "title": result.title},
        "reproducibility": {
            "config": cfg.to_dict(),
            "config_fingerprint_sha256": cfg.fingerprint(),
            "seed": cfg.seed,
            "software": software_versions(),
            "note": "Aynı config.json, aynı tohum ve aynı yazılım sürümleriyle simülatör sonuçları bit-bit tekrarlanır.",
        },
        "backend": result.backend,
        "sections": {
            "mathematics": result.mathematics,
            "hypothesis": result.hypothesis_text,
            "result_summary": an.summary,
            "hypothesis_outcome": None
            if an.hypothesis is None
            else {
                "statement": an.hypothesis.statement,
                "criterion": an.hypothesis.criterion,
                "supported": an.hypothesis.supported,
                "verdict": an.hypothesis.verdict,
                "evidence": an.hypothesis.evidence,
            },
            "physical_inferences": an.inferences,
        },
        "metrics": an.metrics,
        "series": [s.__dict__ for s in an.series],
        "tables": an.tables,
        "bloch_vectors": an.bloch,
        "distributions": [{"label": x.label, "counts": x.counts, "theory": x.theory} for x in an.distributions],
        "circuits": [
            {
                "label": r.label,
                "shots": r.shots,
                "counts": r.counts,
                "theory": r.theory,
                "meta": r.meta,
                **({"qasm3": circuit_qasm(r.circuit)} if include_circuits else {}),
            }
            for r in result.records
        ],
        "states": [
            {
                "label": s.label,
                "noisy": s.noisy,
                "n_qubits": s.n_qubits,
                **(
                    {"density_matrix": _complex_matrix(s.density_matrix)}
                    if s.n_qubits <= MAX_DM_QUBITS
                    else {"density_matrix": "çok büyük; yalnızca Bloch vektörleri kaydedildi"}
                ),
                **({"statevector": _complex_matrix(s.statevector)} if s.statevector is not None and s.n_qubits <= MAX_DM_QUBITS else {}),
            }
            for s in result.snapshots
        ],
        "warnings": result.warnings,
    }
    return _clean(d)


def result_to_json(result: ExperimentResult, include_circuits: bool = True) -> str:
    return json.dumps(result_to_dict(result, include_circuits), ensure_ascii=False, indent=2)


def _csv(rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> str:
    buf = io.StringIO()
    if not rows:
        return ""
    fieldnames = fieldnames or list(dict.fromkeys(k for r in rows for k in r))
    w = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow({k: _clean(v) for k, v in r.items()})
    return buf.getvalue()


def counts_to_csv(result: ExperimentResult) -> str:
    rows = []
    for r in result.records:
        tot = sum(r.counts.values()) or 1
        keys = sorted(set(r.counts) | set(r.theory or {}))
        for k in keys:
            rows.append(
                {
                    "run_id": result.run_id,
                    "experiment": result.experiment_id,
                    "backend": result.backend.get("name"),
                    "circuit": r.label,
                    "outcome": k,
                    "counts": r.counts.get(k, 0),
                    "shots": r.shots,
                    "empirical_prob": r.counts.get(k, 0) / tot,
                    "theory_prob": (r.theory or {}).get(k, "") if r.theory is not None else "",
                }
            )
    return _csv(rows)


def metrics_to_csv(result: ExperimentResult) -> str:
    rows = [{"run_id": result.run_id, "metric": k, "value": v} for k, v in result.metrics.items()]
    if result.analysis.hypothesis:
        h = result.analysis.hypothesis
        rows.append({"run_id": result.run_id, "metric": "hipotez_kararı", "value": h.verdict})
    return _csv(rows)


def series_to_csv(result: ExperimentResult) -> str:
    rows = []
    for s in result.analysis.series:
        for i, x in enumerate(s.x):
            rows.append(
                {
                    "series": s.name,
                    "group": s.group,
                    "x": x,
                    "y": s.y[i] if s.y is not None else "",
                    "y_theory": s.y_theory[i] if s.y_theory is not None else "",
                    "y_err": s.y_err[i] if s.y_err is not None else "",
                    "x_label": s.x_label,
                    "y_label": s.y_label,
                }
            )
    return _csv(rows)


def table_to_csv(result: ExperimentResult, name: str) -> str:
    return _csv(result.analysis.tables.get(name, []))


def bundle_files(result: ExperimentResult) -> dict[str, str]:
    files = {
        "config.json": json.dumps(
            {"config": result.config.to_dict(), "fingerprint": result.config.fingerprint(), "software": software_versions()},
            ensure_ascii=False,
            indent=2,
        ),
        "result.json": result_to_json(result),
        "counts.csv": counts_to_csv(result),
        "metrics.csv": metrics_to_csv(result),
    }
    sc = series_to_csv(result)
    if sc:
        files["series.csv"] = sc
    for name in result.analysis.tables:
        files[f"table_{name}.csv"] = table_to_csv(result, name)
    return files


def bundle_zip(result: ExperimentResult) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in bundle_files(result).items():
            z.writestr(f"{result.experiment_id}_{result.run_id}/{name}", text)
    return buf.getvalue()


def save_run(result: ExperimentResult, root: str | Path = "data/runs") -> Path:
    folder = Path(root) / f"{result.created_at[:10]}_{result.experiment_id}_{result.run_id}"
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in bundle_files(result).items():
        (folder / name).write_text(text, encoding="utf-8")
    return folder


def load_config(path: str | Path) -> ExperimentConfig:
    """config.json ya da result.json dosyasından yapılandırmayı yükler."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if "config" in data:
        cfg = data["config"]
    elif "reproducibility" in data:
        cfg = data["reproducibility"]["config"]
    else:
        cfg = data
    return ExperimentConfig.from_dict(cfg)
