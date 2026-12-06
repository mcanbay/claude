"""Paylaşılabilir statik vitrin sayfası için deney sonuçlarını üretir.

Her deney, birkaç parametre ön ayarında gerçek qlab koduyla (Qiskit Aer) koşturulur ve
sonuçlar tek bir JSON'a yazılır; tools/showcase_template.html bu JSON'u gömerek
bağımsız bir HTML sayfası üretir.

    python tools/build_showcase.py out/index.html
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from qlab import __version__  # noqa: E402
from qlab import measurement as M  # noqa: E402
from qlab.backends import AerSimulatorBackend  # noqa: E402
from qlab.config import BasisSpec, NoiseSpec, StateSpec  # noqa: E402
from qlab.experiments import get_experiment  # noqa: E402
from qlab.export import software_versions  # noqa: E402
from qlab.philosophy import CONCEPTS, DISCLAIMER, NOTE_KIND, prompts_for  # noqa: E402

SHOTS = 2048
SEED = 1234


def r(x, nd=4):
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return x
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(x) or math.isinf(x):
        return str(x)
    return float(f"{x:.{nd}g}")


def hist(title, dists, max_out=16):
    """dists: [(ad, sayım|olasılık dict, teori dict|None)] → gruplu histogram."""
    keys = set()
    for _, c, t in dists:
        keys |= set(c) | set(t or {})
    score = {}
    for _, c, t in dists:
        tot = sum(c.values()) or 1
        for k in keys:
            score[k] = max(score.get(k, 0), c.get(k, 0) / tot, (t or {}).get(k, 0))
    keys = sorted(sorted(keys, key=lambda k: -score[k])[:max_out])
    groups = []
    for name, c, t in dists:
        tot = sum(c.values()) or 1
        groups.append({"name": name, "values": [r(c.get(k, 0) / tot) for k in keys]})
        if t is not None:
            groups.append({"name": f"{name} — teori", "values": [r(t.get(k, 0)) for k in keys], "theory": True})
    return {"type": "hist", "title": title, "outcomes": keys, "groups": groups, "truncated": len(score) > len(keys)}


def lines(title, series, xlabel, ylabel, yrange=None):
    out = []
    for s in series:
        out.append({
            "name": s.name,
            "x": [r(v) for v in s.x],
            "y": None if s.y is None else [r(v) for v in s.y],
            "yth": None if s.y_theory is None else [r(v) for v in s.y_theory],
            "err": None if s.y_err is None else [r(v) for v in s.y_err],
        })
    return {"type": "line", "title": title, "xlabel": xlabel, "ylabel": ylabel, "series": out, "yrange": yrange}


def bars(title, items, refs=(), lo=None, hi=None):
    return {"type": "bars", "title": title, "items": [{"label": a, "value": r(b), "theory": r(c)} for a, b, c in items],
            "refs": [{"label": a, "value": r(b)} for a, b in refs], "lo": lo, "hi": hi}


def figures(eid, res):
    an = res.analysis
    cfg = res.config
    g = {}
    for s in an.series:
        g.setdefault(s.group, []).append(s)
    if eid == "superposition":
        d = an.distributions[0]
        figs = [hist(f"{cfg.basis.label()} bazında ölçüm: deney ve Born kuralı", [("deney", d.counts, d.theory)])]
        tomo = an.tables["qubit_bazında"]
        items = []
        for row in tomo[:3]:
            for a in "xyz":
                items.append((f"q{row['qubit']} ⟨{a.upper()}⟩", row.get(f"{a}_deney", 0), row[f"{a}_teori"]))
        figs.append(bars("Tomografi: Bloch vektörü bileşenleri", items, (), -1, 1))
        return figs
    if eid == "interference":
        return [lines("Faz taraması: P(q0 = 0)", g["girişim"], "faz φ [rad]", "olasılık", [0, 1])]
    if eid == "pure_vs_mixed":
        D = {x.label: x for x in an.distributions}
        lb = cfg.basis.label()
        return [
            hist("Z bazında: ayırt edilemez", [("saf", D["saf | Z"].counts, D["saf | Z"].theory), ("karışım", D["karışım | Z"].counts, D["karışım | Z"].theory)]),
            hist(f"{lb} bazında: ayrışma", [("saf", D[f"saf | {lb}"].counts, D[f"saf | {lb}"].theory), ("karışım", D[f"karışım | {lb}"].counts, D[f"karışım | {lb}"].theory)]),
        ]
    if eid == "entanglement":
        m = res.metrics
        n = cfg.n_qubits
        return [
            bars("Dolanıklık tanıkları ve eşikleri", [
                ("Σ = |XX|+|YY|+|ZZ|", m["Σ = |XX|+|YY|+|ZZ| (deney)"], m["Σ (teori)"]),
                ("F_GHZ", m["F_GHZ (deney)"], m["F_GHZ (teori)"]),
            ], (("Σ ayrılabilir sınırı = 1", 1), ("F eşiği = 0.5", 0.5)), 0, 3.1),
            bars("İki-qubit korelasyonları (q0, q1)", [("⟨X0X1⟩", m["⟨X0X1⟩"], None), ("⟨Y0Y1⟩", m["⟨Y0Y1⟩"], None), ("⟨Z0Z1⟩", m["⟨Z0Z1⟩"], None),
                                                      (f"⟨Z^⊗{n}⟩", m[f"⟨Z^⊗{n}⟩ (deney)"], None), (f"⟨X^⊗{n}⟩", m[f"⟨X^⊗{n}⟩ (deney)"], None)], (), -1, 1),
        ]
    if eid == "bell":
        m = res.metrics
        n = cfg.n_qubits
        name = "S (CHSH)" if n == 2 else f"⟨M_{n}⟩ (Mermin)"
        figs = [bars(f"{name}: ölçülen değer ve sınırlar", [(f"|{name}| deney", abs(m[f"{name} — deney"]), abs(m[f"{name} — teori"]))],
                     (("yerel gizli değişken sınırı", m["yerel gizli değişken sınırı"]), ("kuantum maksimumu", m["kuantum maksimumu"])), 0, m["kuantum maksimumu"] * 1.08)]
        rows = an.tables["korelasyonlar"][:16]
        figs.append(bars("Korelasyon terimleri E (deney ve teori)", [(x["terim"], x["E_deney"], x["E_teori"]) for x in rows], (), -1, 1))
        return figs
    if eid == "decoherence":
        return [
            lines("Loschmidt sadakati F(t)", g["sadakat"], "bekleme t [µs]", "olasılık", [0, 1]),
            lines("GHZ koherensi: boyutla hızlanan sönüm (teori)", g["olcekleme"], "t [µs]", "|ρ₀₁(t)| / |ρ₀₁(0)|", [0, 1]),
            lines("q0 Bloch bileşenleri (QuTiP mesolve)", g["bloch"], "t [µs]", "beklenen değer", [-1, 1]),
        ]
    if eid == "delayed_choice":
        return [lines("Koşullu girişim eğrileri", g["gecikmeli"], "faz φ [rad]", "olasılık", [0, 1]),
                lines("Seçim önce / sonra: χ² homojenlik p-değeri", g["sira"], "faz φ [rad]", "p", [0, 1])]
    if eid == "zeno":
        return [lines("Hayatta kalma olasılığı ve ölçüm sayısı", g["zeno"], "ölçüm sayısı N", "olasılık", [0, 1]),
                lines("Teorik limit N → 200", g["limit"], "N", "olasılık", [0, 1])]
    return []


def compact_metrics(m):
    out = []
    for k, v in m.items():
        if isinstance(v, (dict, list)):
            continue
        out.append([k, r(v) if not isinstance(v, str) else v])
    return out


# --- ön ayarlar -----------------------------------------------------------
NOISE = [("ideal", NoiseSpec()), ("depolarizasyon 1%", NoiseSpec("depolarizing", 0.01)), ("depolarizasyon 5%", NoiseSpec("depolarizing", 0.05))]
NOISE2 = NOISE[:1] + [("birleşik 2%", NoiseSpec("combined", 0.02))]


def presets(eid):
    """(boyut adları, [(seçim etiketleri, cfg değiştirici)])"""
    if eid == "superposition":
        dims = ("Göreli faz φ (|+φ⟩ durumu, X bazı)", "Gürültü")
        opts = []
        for (pl, ph), (nl, ns) in itertools.product([("0°", 0), ("60°", 60), ("120°", 120), ("180°", 180)], [NOISE[0], ("okuma hatası 8%", NoiseSpec("readout", 0.08))]):
            def f(c, ph=ph, ns=ns):
                c.n_qubits = 2
                c.state = StateSpec("product", math.pi / 2, math.radians(ph))
                c.basis = BasisSpec("X")
                c.noise = ns
            opts.append(((pl, nl), f))
        return dims, opts
    if eid == "interference":
        dims = ("Yol-bilgisi dedektörü θ_d", "Gürültü")
        opts = []
        for (wl, w), (nl, ns) in itertools.product([("kapalı", None), ("60°", 60), ("120°", 120), ("180°", 180)], NOISE):
            def f(c, w=w, ns=ns):
                c.n_qubits = 2
                c.params.update(which_path=w is not None, marker_strength=math.radians(w or 180), sweep_points=25)
                c.noise = ns
            opts.append(((wl, nl), f))
        return dims, opts
    if eid == "pure_vs_mixed":
        dims = ("Karışım oranı λ", "Gürültü")
        opts = []
        for (ll, lam), (nl, ns) in itertools.product([("0 (saf)", 0.0), ("0.5", 0.5), ("1 (tam karışım)", 1.0)], NOISE[:2]):
            def f(c, lam=lam, ns=ns):
                c.n_qubits = 1
                c.params["mixing"] = lam
                c.noise = ns
            opts.append(((ll, nl), f))
        return dims, opts
    if eid == "entanglement":
        dims = ("Durum", "Gürültü")
        states = [("Bell Φ⁺ (2q)", 2, StateSpec("ghz")), ("Bell Ψ⁻ (2q)", 2, StateSpec("bell", bell_variant="psi-")),
                  ("GHZ (4q)", 4, StateSpec("ghz")), ("W (3q)", 3, StateSpec("w")), ("çarpım |++⟩ (2q)", 2, StateSpec("product", math.pi / 2, 0))]
        opts = []
        for (sl, n, st), (nl, ns) in itertools.product(states, NOISE):
            def f(c, n=n, st=st, ns=ns):
                c.n_qubits = n
                c.state = st
                c.noise = ns
            opts.append(((sl, nl), f))
        return dims, opts
    if eid == "bell":
        dims = ("Test", "Gürültü")
        tests = [("CHSH, Φ⁺ (2q)", 2, StateSpec("ghz")), ("CHSH, çarpım durum", 2, StateSpec("product", math.pi / 2, 0)),
                 ("Mermin (3q)", 3, StateSpec("ghz")), ("Mermin (4q)", 4, StateSpec("ghz"))]
        noises = NOISE[:1] + [("depolarizasyon 5%", NoiseSpec("depolarizing", 0.05)), ("depolarizasyon 15%", NoiseSpec("depolarizing", 0.15))]
        opts = []
        for (tl, n, st), (nl, ns) in itertools.product(tests, noises):
            def f(c, n=n, st=st, ns=ns):
                c.n_qubits = n
                c.state = st
                c.noise = ns
            opts.append(((tl, nl), f))
        return dims, opts
    if eid == "decoherence":
        dims = ("Başlangıç durumu", "Kapı gürültüsü")
        opts = []
        for (sl, n, st), (nl, ns) in itertools.product([("|+⟩ (1q)", 1, StateSpec("ghz")), ("GHZ (3q)", 3, StateSpec("ghz")), ("GHZ (6q)", 6, StateSpec("ghz"))], NOISE[:2]):
            def f(c, n=n, st=st, ns=ns):
                c.n_qubits = n
                c.state = st
                c.noise = ns
                c.params["points"] = 13
            opts.append(((sl, nl), f))
        return dims, opts
    if eid == "delayed_choice":
        dims = ("Seçim açısı α", "Seçim türü")
        opts = []
        for (al, a), (ml, mode) in itertools.product([("45°", 45), ("90°", 90), ("135°", 135)], [("kuantum", "quantum"), ("klasik (ara ölçüm)", "classical")]):
            def f(c, a=a, mode=mode):
                c.n_qubits = 2
                c.params.update(alpha=math.radians(a), mode=mode, sweep_points=17)
            opts.append(((al, ml), f))
        return dims, opts
    if eid == "zeno":
        dims = ("Ölçüm biçimi", "Gürültü")
        opts = []
        for (ml, mode, n, N), (nl, ns) in itertools.product([("ara-devre ölçüm, N ≤ 20", "mid_circuit", 1, 20), ("yardımcı qubit (CNOT kaydı), N ≤ 8", "ancilla", 8, 8)], NOISE):
            def f(c, mode=mode, n=n, N=N, ns=ns):
                c.n_qubits = n
                c.params.update(mode=mode, n_measurements=N)
                c.noise = ns
            opts.append(((ml, nl), f))
        return dims, opts
    raise KeyError(eid)


ORDER = ["superposition", "interference", "pure_vs_mixed", "entanglement", "bell", "decoherence", "delayed_choice", "zeno"]
SLUG = {"superposition": "superpozisyon", "interference": "girisim", "pure_vs_mixed": "saf-karisim", "entanglement": "dolaniklik",
        "bell": "bell", "decoherence": "dekoherens", "delayed_choice": "gecikmeli-secim", "zeno": "zeno"}


def build():
    data = {"version": __version__, "software": software_versions(), "shots": SHOTS, "seed": SEED, "experiments": [],
            "philosophy": {"kind": NOTE_KIND, "disclaimer": DISCLAIMER,
                           "concepts": [{"name": c.name, "term": c.classical_term, "definition": c.definition, "questions": list(c.quantum_questions),
                                         "sources": list(c.sources), "caution": c.caution} for c in CONCEPTS.values()]}}
    for eid in ORDER:
        exp = get_experiment(eid)
        dims, opts = presets(eid)
        entry = {"id": eid, "slug": SLUG[eid], "title": exp.title, "summary": exp.summary, "dims": dims,
                 "prompts": [{"concept": p.concept.name, "q": p.question} for p in prompts_for(eid)], "presets": {}}
        for labels, mod in opts:
            cfg = exp.default_config()
            cfg.shots, cfg.seed = SHOTS, SEED
            mod(cfg)
            res = exp.run(cfg, AerSimulatorBackend(cfg.noise))
            h = res.analysis.hypothesis
            entry["presets"]["|".join(labels)] = {
                "n": cfg.n_qubits, "fingerprint": cfg.fingerprint()[:16], "run_id": res.run_id, "backend": res.backend["name"],
                "config": cfg.to_dict(),
                "verdict": h.verdict, "supported": h.supported, "statement": h.statement, "criterion": h.criterion, "evidence": h.evidence,
                "summary": res.analysis.summary, "inferences": res.analysis.inferences, "metrics": compact_metrics(res.metrics),
                "figures": figures(eid, res), "circuits": len(res.records),
            }
            entry.setdefault("mathematics", res.mathematics)
            entry.setdefault("hypothesis", res.hypothesis_text)
            print(f"{eid:15s} {labels} → {h.verdict}", flush=True)
        data["experiments"].append(entry)
    return data


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "showcase/index.html")
    data = build()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = (Path(__file__).parent / "showcase_template.html").read_text(encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tpl.replace("/*__DATA__*/null", payload), encoding="utf-8")
    print(f"{out} yazıldı ({out.stat().st_size / 1024:.0f} KB)")
