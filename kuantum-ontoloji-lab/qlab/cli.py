"""Komut satırı arayüzü: deney koşturma, yeniden üretme, listeleme.

Örnekler:
    python -m qlab list
    python -m qlab run bell -n 2 --shots 4096 --noise depolarizing --level 0.02 --out data/runs
    python -m qlab run zeno --param n_measurements=20 --param mode=mid_circuit
    python -m qlab replay data/runs/<klasör>/config.json --check
"""

from __future__ import annotations

import argparse
import json
import sys

from .backends import create_backend
from .config import NOISE_MODELS, NoiseSpec
from .experiments import EXPERIMENTS, get_experiment
from .export import load_config, save_run


def _parse_value(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def _print_result(result) -> None:
    h = result.analysis.hypothesis
    print(f"\n=== {result.title} — koşu {result.run_id} ({result.backend['name']}, {result.duration_s:.2f} sn) ===")
    print(result.analysis.summary)
    if h:
        print(f"\nHipotez: {h.statement}\nKarar: {h.verdict}  [{h.criterion}]\nKanıt: {h.evidence}")
    print("\nFiziksel çıkarımlar:")
    for i in result.analysis.inferences:
        print(f"  • {i}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="qlab", description="Kuantum Ontolojisi Araştırma Laboratuvarı")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="Deneyleri listele")

    r = sub.add_parser("run", help="Deney koştur")
    r.add_argument("experiment", choices=sorted(EXPERIMENTS))
    r.add_argument("-n", "--qubits", type=int)
    r.add_argument("--shots", type=int, default=1024)
    r.add_argument("--seed", type=int, default=1234)
    r.add_argument("--noise", choices=NOISE_MODELS, default="none")
    r.add_argument("--level", type=float, default=0.0)
    r.add_argument("--backend", default="aer")
    r.add_argument("--param", action="append", default=[], help="ad=değer (JSON)")
    r.add_argument("--out", help="Sonuç klasörü kökü (CSV/JSON)")

    rp = sub.add_parser("replay", help="config.json/result.json'dan yeniden koştur")
    rp.add_argument("path")
    rp.add_argument("--backend", default="aer")
    rp.add_argument("--out")
    rp.add_argument("--check", action="store_true", help="Kaydedilmiş sayımlarla birebir eşleşmeyi doğrula")

    a = ap.parse_args(argv)
    if a.cmd == "list":
        for e in EXPERIMENTS.values():
            print(f"{e.id:16s} {e.title}  [{e.min_qubits}–{e.max_qubits} qubit]  — {e.summary}")
        return 0
    if a.cmd == "run":
        exp = get_experiment(a.experiment)
        cfg = exp.default_config(a.qubits)
        cfg.shots, cfg.seed = a.shots, a.seed
        cfg.noise = NoiseSpec(a.noise, a.level)
        for kv in a.param:
            k, _, v = kv.partition("=")
            cfg.params[k] = _parse_value(v)
        backend = create_backend(a.backend, noise=cfg.noise)
        result = exp.run(cfg, backend)
        _print_result(result)
        if a.out:
            print(f"\nKaydedildi: {save_run(result, a.out)}")
        return 0
    if a.cmd == "replay":
        cfg = load_config(a.path)
        exp = get_experiment(cfg.experiment_id)
        backend = create_backend(a.backend, noise=cfg.noise)
        result = exp.run(cfg, backend)
        _print_result(result)
        if a.check:
            from pathlib import Path

            res_path = Path(a.path).with_name("result.json")
            saved = json.loads(res_path.read_text(encoding="utf-8"))
            old = {c["label"]: c["counts"] for c in saved["circuits"]}
            same = all(old.get(r.label) == r.counts for r in result.records)
            print(f"\nTekrarlanabilirlik denetimi: {'BİREBİR AYNI ✓' if same else 'FARKLI ✗'}")
            if not same:
                return 2
        if a.out:
            print(f"\nKaydedildi: {save_run(result, a.out)}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
