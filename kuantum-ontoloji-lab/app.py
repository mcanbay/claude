"""Kuantum Ontolojisi Araştırma Laboratuvarı — Streamlit arayüzü.

Çalıştırma:  streamlit run app.py
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from qlab import __version__
from qlab.analysis import bloch_vectors, reduced, state_summary
from qlab.backends import available_backends, create_backend
from qlab.comparison import compare_results
from qlab.config import (
    BELL_VARIANTS,
    NOISE_LABELS,
    NOISE_MODELS,
    STATE_KIND_LABELS,
    STATE_KINDS,
    BasisSpec,
    ConfigError,
    ExperimentConfig,
    NoiseSpec,
    StateSpec,
)
from qlab.experiments import EXPERIMENTS, get_experiment
from qlab.export import bundle_zip, circuit_qasm, counts_to_csv, load_config, metrics_to_csv, result_to_json, save_run, series_to_csv, table_to_csv
from qlab.philosophy import (
    CONCEPTS,
    DISCLAIMER,
    EPISTEMIC_STATUSES,
    INTERPRETATIONS,
    NOTE_KIND,
    NoteError,
    NoteStore,
    PhilosophicalNote,
    prompts_for,
    reference_from_result,
)
from qlab.states import dirac_notation, theta_from_p0
from qlab.visualization import (
    bloch_figure,
    circuit_figure,
    circuit_text,
    comparison_histogram,
    correlation_heatmap,
    density_matrix_3d,
    density_matrix_figure,
    histogram_figure,
    series_figures,
    statevector_figure,
)

DATA_DIR = Path(os.environ.get("QLAB_DATA_DIR", Path(__file__).parent / "data"))
SHOT_OPTIONS = [64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768]

st.set_page_config(page_title="Kuantum Ontolojisi Laboratuvarı", page_icon="⚛️", layout="wide")


# ----------------------------------------------------------------------
# Yardımcılar
# ----------------------------------------------------------------------
def fmt_value(v):
    if isinstance(v, bool):
        return "evet" if v else "hayır"
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return str(v)
        return f"{v:.6g}"
    return str(v)


def metrics_frame(metrics: dict) -> pd.DataFrame:
    return pd.DataFrame([{"metrik": k, "değer": fmt_value(v)} for k, v in metrics.items()])


def verdict_box(h):
    if h is None:
        return
    text = f"**Hipotez:** {h.statement}\n\n**Ölçüt:** {h.criterion}\n\n**Kanıt:** {h.evidence}"
    if h.supported is True:
        st.success(f"✅ {h.verdict}\n\n{text}")
    elif h.supported is False:
        st.error(f"❌ {h.verdict}\n\n{text}")
    else:
        st.info(f"➖ {h.verdict}\n\n{text}")


def note_store() -> NoteStore:
    if "notes" not in st.session_state:
        st.session_state.notes = NoteStore(DATA_DIR / "philosophy_notes.json")
    return st.session_state.notes


# ----------------------------------------------------------------------
# Kenar çubuğu: deney yapılandırması
# ----------------------------------------------------------------------
def param_widget(exp, spec, key_prefix: str):
    key = f"{key_prefix}_{spec.name}"
    if spec.kind == "bool":
        return st.checkbox(spec.label, value=spec.default, key=key, help=spec.help or None)
    if spec.kind == "choice":
        labels = dict(zip(spec.choices, spec.choice_labels or spec.choices))
        return st.selectbox(spec.label, spec.choices, index=spec.choices.index(spec.default), format_func=lambda c: labels[c], key=key, help=spec.help or None)
    if spec.kind == "angle":
        deg = st.slider(f"{spec.label} [°]", float(math.degrees(spec.min)), float(math.degrees(spec.max)), float(math.degrees(spec.default)), 1.0, key=key, help=spec.help or None)
        return math.radians(deg)
    if spec.kind == "int":
        return st.slider(spec.label, int(spec.min), int(spec.max), int(spec.default), key=key, help=spec.help or None)
    return st.number_input(spec.label, float(spec.min), float(spec.max), float(spec.default), float(spec.step or 0.01), key=key, help=spec.help or None)


def sidebar_config() -> tuple[ExperimentConfig | None, dict]:
    st.sidebar.title("⚛️ Deney Paneli")
    eid = st.sidebar.selectbox("Deney modülü", list(EXPERIMENTS), format_func=lambda k: f"{list(EXPERIMENTS).index(k) + 1}. {EXPERIMENTS[k].title}", key="eid")
    exp = get_experiment(eid)
    st.sidebar.caption(exp.summary)

    st.sidebar.subheader("Genel")
    n = st.sidebar.slider("Qubit sayısı", exp.min_qubits, exp.max_qubits, exp.default_qubits, key=f"{eid}_n")
    shots = st.sidebar.select_slider("Ölçüm sayısı (shots)", SHOT_OPTIONS, value=1024, key="shots")
    fixed_seed = st.sidebar.checkbox("Sabit tohum (tekrarlanabilir)", value=True, key="fixed_seed")
    seed = int(st.sidebar.number_input("Tohum (seed)", 0, 2**31 - 1, 1234, key="seed")) if fixed_seed else None

    state = replace(exp.default_state) if exp.default_state else StateSpec()
    if exp.uses_state:
        st.sidebar.subheader("Kuantum durumu")
        kinds = [k for k in STATE_KINDS if not (k == "bell" and n < 2)]
        default_kind = state.kind if state.kind in kinds else "product"
        kind = st.sidebar.selectbox("Durum ailesi", kinds, index=kinds.index(default_kind), format_func=lambda k: STATE_KIND_LABELS[k], key=f"{eid}_kind")
        state = StateSpec(kind=kind)
        if kind in ("product", "ghz"):
            p0 = st.sidebar.slider("Genlik: |α|² = P(|0…⟩)", 0.0, 1.0, 0.5, 0.01, key=f"{eid}_p0",
                                   help="|α| = cos(θ/2), |β| = sin(θ/2). Çarpım durumunda her qubit için geçerlidir.")
            phi = st.sidebar.slider("Göreli faz φ [°]", 0.0, 360.0, 0.0, 1.0, key=f"{eid}_phi")
            state.theta, state.phi = theta_from_p0(p0), math.radians(phi)
            st.sidebar.caption(f"α = {math.sqrt(p0):.3f},  β = {math.sqrt(1 - p0):.3f}·e^(i·{phi:.0f}°)")
        elif kind == "bell":
            state.bell_variant = st.sidebar.selectbox("Bell durumu", BELL_VARIANTS, format_func=lambda v: {"phi+": "Φ⁺", "phi-": "Φ⁻", "psi+": "Ψ⁺", "psi-": "Ψ⁻"}[v], key=f"{eid}_bell")
        elif kind == "basis":
            state.bitstring = st.sidebar.text_input("Bit dizisi (q_{n−1}…q_0)", "0" * n, key=f"{eid}_bits_{n}")
        elif kind == "custom":
            default_amp = ", ".join(["0.7071"] + ["0"] * (2**n - 2) + ["0.7071"]) if n <= 4 else ""
            state.amplitudes = st.sidebar.text_area(f"{2**n} genlik (virgülle; ör. 0.5+0.5j, 0.7@45)", default_amp, key=f"{eid}_amps_{n}")

    basis = BasisSpec(name=exp.default_basis)
    if exp.uses_basis:
        st.sidebar.subheader("Ölçüm bazı")
        names = ["Z", "X", "Y", "custom"]
        bname = st.sidebar.radio("Baz", names, index=names.index(exp.default_basis), horizontal=True, key=f"{eid}_basis",
                                 format_func=lambda b: "özel n(θ,φ)" if b == "custom" else b)
        basis = BasisSpec(name=bname)
        if bname == "custom":
            basis.theta = math.radians(st.sidebar.slider("Baz yönü θ [°]", 0.0, 180.0, 45.0, 1.0, key=f"{eid}_bth"))
            basis.phi = math.radians(st.sidebar.slider("Baz yönü φ [°]", 0.0, 360.0, 0.0, 1.0, key=f"{eid}_bph"))

    params = {}
    if exp.params:
        st.sidebar.subheader("Deney parametreleri")
        with st.sidebar:
            for spec in exp.params:
                params[spec.name] = param_widget(exp, spec, eid)

    st.sidebar.subheader("Gürültü")
    model = st.sidebar.selectbox("Gürültü modeli", NOISE_MODELS, format_func=lambda m: NOISE_LABELS[m], key="noise_model")
    level = 0.0
    if model != "none":
        level = st.sidebar.slider("Gürültü seviyesi (kapı başına hata olasılığı)", 0.0, 0.2, 0.01, 0.001, format="%.3f", key="noise_level")
    noise = NoiseSpec(model=model, level=level)

    st.sidebar.subheader("Arka uç")
    entries = {e.key: e for e in available_backends() if e.kind != "external"}
    bkey = st.sidebar.selectbox("Çalıştırma ortamı", list(entries), format_func=lambda k: entries[k].label, key="backend")
    backend_kwargs: dict = {"noise": noise}
    if bkey == "fake":
        from qlab.backends.qiskit_adapter import fake_backend_names

        names = fake_backend_names()
        backend_kwargs["fake_name"] = st.sidebar.selectbox("Sahte cihaz", names, index=names.index("FakeManilaV2") if "FakeManilaV2" in names else 0, key="fake_name")
    elif bkey == "ibm":
        backend_kwargs["token"] = st.sidebar.text_input("IBM Quantum API token (kaydedilmez)", type="password", key="ibm_token") or None
        backend_kwargs["instance"] = st.sidebar.text_input("Instance / CRN (isteğe bağlı)", key="ibm_instance") or None
        backend_kwargs["backend_name"] = st.sidebar.text_input("Cihaz adı (boş: en az meşgul)", key="ibm_device") or None
        st.sidebar.warning("Gerçek donanım işleri kuyrukta bekleyebilir ve kota tüketir.")
    if bkey in ("fake", "ibm") and noise.model != "none":
        st.sidebar.caption("Not: Donanım/sahte donanımda gürültü cihazın kendisinden gelir; yukarıdaki gürültü modeli yalnızca Aer içindir.")

    cfg = ExperimentConfig(experiment_id=eid, n_qubits=n, shots=shots, seed=seed, state=state, basis=basis, noise=noise, params=params)
    try:
        exp.validate(cfg)
    except ConfigError as exc:
        st.sidebar.error(str(exc))
        return None, {"key": bkey, "kwargs": backend_kwargs}
    return cfg, {"key": bkey, "kwargs": backend_kwargs}


# ----------------------------------------------------------------------
# Sonuç görünümleri
# ----------------------------------------------------------------------
def show_visuals(result):
    an = result.analysis
    tabs = st.tabs(["📊 Histogram", "🧮 Durum vektörü", "🟦 Yoğunluk matrisi", "🌐 Bloch küresi", "🔌 Kuantum devresi", "📈 Eğriler", "📋 Tablolar"])

    with tabs[0]:
        if an.distributions:
            labels = [d.label for d in an.distributions]
            choice = st.selectbox("Dağılım", labels, key="hist_sel")
            d = an.distributions[labels.index(choice)]
            st.plotly_chart(histogram_figure(d.counts, d.theory, title=f"Ölçüm histogramı — {d.label}"), width="stretch")
            st.caption("Hata çubukları: binom standart hatası √(p(1−p)/N). Teori: gürültüsüz ideal devrenin kesin olasılıkları.")

    with tabs[1]:
        svs = [s for s in result.snapshots if s.statevector is not None]
        if not svs:
            st.info("Bu deneyin temsil durumu saf değil (karışık) ya da ara ölçümler içeriyor; yoğunluk matrisine bakınız.")
        else:
            s = svs[0] if len(svs) == 1 else svs[[x.label for x in svs].index(st.selectbox("Durum", [x.label for x in svs], key="sv_sel"))]
            st.markdown(f"**{s.label}:**  " + dirac_notation(s.statevector, s.n_qubits, max_terms=16))
            st.plotly_chart(statevector_figure(s.statevector, title="Durum vektörü: yükseklik |c|², renk faz"), width="stretch")
            with st.expander("Genlik tablosu"):
                rows = [{"|b⟩": format(i, f"0{s.n_qubits}b"), "Re": a.real, "Im": a.imag, "|c|": abs(a), "faz [°]": math.degrees(np.angle(a)), "|c|²": abs(a) ** 2}
                        for i, a in enumerate(s.statevector) if abs(a) > 1e-9]
                st.dataframe(pd.DataFrame(rows[:1024]), width="stretch", hide_index=True)

    with tabs[2]:
        if not result.snapshots:
            st.info("Durum anlık görüntüsü yok.")
        else:
            labels = [s.label for s in result.snapshots]
            s = result.snapshots[labels.index(st.selectbox("Durum", labels, key="dm_sel"))]
            rho = s.density_matrix
            sn = s.n_qubits
            if sn > 6:
                keep = st.multiselect("İndirgenmiş yoğunluk matrisi için qubitler (en çok 6)", list(range(sn)), default=[0, 1], max_selections=6, key="dm_keep")
                keep = sorted(keep) or [0]
                rho = reduced(rho, keep).data
                st.caption(f"Tam matris 2^{sn}×2^{sn}; diğer qubitler izlendi (partial trace). Gösterilen: q{keep}")
            c1, c2 = st.columns([1, 3])
            with c1:
                part = st.radio("Bileşen", ["abs", "real", "imag", "phase"], format_func=lambda p: {"abs": "|ρ|", "real": "Re ρ", "imag": "Im ρ", "phase": "arg ρ"}[p], key="dm_part")
                view3d = st.checkbox("3B görünüm", key="dm_3d")
                summ = state_summary(s.density_matrix) if sn <= 8 else {}
                for k, v in summ.items():
                    st.metric(k, f"{v:.4f}")
            with c2:
                fig = density_matrix_3d(rho, s.label) if view3d else density_matrix_figure(rho, part, s.label)
                st.plotly_chart(fig, width="stretch")

    with tabs[3]:
        vectors = dict(an.bloch)
        for s in result.snapshots:
            if s.n_qubits <= 10:
                vectors[f"durum: {s.label}"] = bloch_vectors(s.density_matrix)
        if not vectors:
            st.info("Bloch vektörü yok.")
        else:
            nq = max(len(v) for v in vectors.values())
            sel = st.selectbox("Qubit", ["tümü"] + [f"q{i}" for i in range(nq)], index=1 if nq > 1 else 0, key="bloch_q")
            chosen = st.multiselect("Gösterilecek vektör kümeleri", list(vectors), default=list(vectors)[:3], key="bloch_sets", placeholder="Küme seçin")
            q = None if sel == "tümü" else int(sel[1:])
            st.plotly_chart(bloch_figure({k: vectors[k] for k in chosen}, an.trajectories, qubit=q), width="stretch")
            st.caption("Çok-qubit durumlarda her qubitin indirgenmiş durumu gösterilir. |r| < 1: karışık indirgenmiş durum (gürültü ya da dolanıklık).")
            rows = [{"küme": k, "qubit": i, "x": v[0], "y": v[1], "z": v[2], "|r|": math.sqrt(sum(c * c for c in v))} for k in chosen for i, v in enumerate(vectors[k])]
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    with tabs[4]:
        labels = [r.label for r in result.records]
        lab = st.selectbox("Devre", labels, key="circ_sel")
        rec = result.records[labels.index(lab)]
        style = st.radio("Çizim", ["Grafik (matplotlib)", "Metin"], horizontal=True, key="circ_style")
        if style.startswith("Grafik") and rec.circuit.size() <= 400:
            try:
                fig = circuit_figure(rec.circuit, scale=0.55)
                st.pyplot(fig, width="content")
            except Exception as exc:  # pragma: no cover
                st.code(circuit_text(rec.circuit))
                st.caption(f"Grafik çizim başarısız: {exc}")
        else:
            st.code(circuit_text(rec.circuit), language=None)
        st.caption(f"Derinlik: {rec.circuit.depth()}, kapı sayıları: {dict(rec.circuit.count_ops())}")
        with st.expander("OpenQASM 3 (donanıma taşınabilir)"):
            st.code(circuit_qasm(rec.circuit) or "—", language=None)

    with tabs[5]:
        figs = series_figures(an.series)
        if not figs:
            st.info("Bu deneyde tarama eğrisi yok.")
        for name, fig in figs:
            st.markdown(f"**{name}**")
            st.plotly_chart(fig, width="stretch")

    with tabs[6]:
        for name, rows in an.tables.items():
            st.markdown(f"**{name}**")
            if name.startswith("korelasyon_") and name[-2:] in ("XX", "YY", "ZZ") and rows:
                c1, c2 = st.columns([1, 1])
                c1.plotly_chart(correlation_heatmap(rows, f"⟨{name[-2]}_i {name[-1]}_j⟩ korelasyonları (köşegen: ⟨{name[-1]}_i⟩)"), width="stretch")
                c2.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
            else:
                st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def comparison_tab(result, cfg):
    st.markdown(
        "Aynı deney yapılandırmasını ikinci bir arka uçta koşturun ve devre devre karşılaştırın. "
        "Gerçek donanım erişiminiz yoksa **sahte donanım** (gerçek IBM cihazlarının kalibrasyon verisiyle gürültü modeli) "
        "ya da başka bir ortamda koşturduğunuz sayımları **JSON olarak** kullanabilirsiniz."
    )
    if result is None:
        st.info("Önce bir deney çalıştırın (A tarafı).")
        return
    entries = {e.key: e for e in available_backends()}
    choice = st.selectbox("B arka ucu", [k for k in entries if k != "aer_ideal"] + ["aer_ideal"], format_func=lambda k: entries[k].label, key="cmp_backend")
    kwargs: dict = {"noise": result.config.noise}
    uploaded = None
    if choice == "fake":
        from qlab.backends.qiskit_adapter import fake_backend_names

        names = fake_backend_names()
        kwargs["fake_name"] = st.selectbox("Sahte cihaz", names, index=names.index("FakeManilaV2") if "FakeManilaV2" in names else 0, key="cmp_fake")
    elif choice == "ibm":
        kwargs["token"] = st.text_input("IBM token", type="password", key="cmp_token") or None
        kwargs["instance"] = st.text_input("Instance", key="cmp_inst") or None
        kwargs["backend_name"] = st.text_input("Cihaz adı", key="cmp_dev") or None
    elif choice == "aer":
        m = st.selectbox("B için gürültü modeli", NOISE_MODELS, index=1, format_func=lambda x: NOISE_LABELS[x], key="cmp_noise")
        lv = st.slider("B gürültü seviyesi", 0.0, 0.2, 0.02, 0.001, key="cmp_level")
        kwargs["noise"] = NoiseSpec(m, lv)
    elif choice == "external":
        st.markdown("**1.** Devreleri indirip istediğiniz donanımda koşturun:")
        qasm_bundle = {r.label: circuit_qasm(r.circuit) for r in result.records}
        template = {r.label: {"<bit dizisi>": "<sayım>"} for r in result.records}
        c1, c2 = st.columns(2)
        c1.download_button("Devreler (QASM3, JSON)", json.dumps(qasm_bundle, ensure_ascii=False, indent=2), f"{result.experiment_id}_devreler_qasm3.json", "application/json")
        c2.download_button("Sayım şablonu (JSON)", json.dumps(template, ensure_ascii=False, indent=2), f"{result.experiment_id}_sayim_sablonu.json", "application/json")
        st.markdown(f"**2.** Sonuçları `{{\"devre adı\": {{\"bit dizisi\": sayım}}}}` biçiminde yükleyin (her devre {result.config.shots} ölçüm):")
        uploaded = st.file_uploader("Harici sayımlar (JSON)", type=["json"], key="cmp_upload")
        if uploaded is not None:
            kwargs = {"counts_by_name": json.loads(uploaded.getvalue().decode("utf-8"))}
    if st.button("▶️ B tarafında çalıştır ve karşılaştır", type="primary", disabled=(choice == "external" and uploaded is None)):
        try:
            with st.spinner("B arka ucunda çalışıyor…"):
                backend = create_backend(choice, **kwargs)
                exp = get_experiment(result.experiment_id)
                res_b = exp.run(result.config, backend)
            st.session_state.result_b = res_b
        except Exception as exc:
            st.error(f"B tarafı çalıştırılamadı: {exc}")
    res_b = st.session_state.get("result_b")
    if res_b is None or res_b.experiment_id != result.experiment_id:
        return
    try:
        rep = compare_results(result, res_b)
    except ValueError as exc:
        st.error(str(exc))
        return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ortalama TVD", f"{rep.mean_tvd:.4f}")
    c2.metric("Ortalama Hellinger sadakati", f"{rep.mean_hellinger:.4f}")
    c3.metric(f"A: {rep.backend_a}", rep.verdict_a)
    c4.metric(f"B: {rep.backend_b}", rep.verdict_b)
    st.caption("TVD = ½Σ|p_A − p_B|; Hellinger sadakati = (Σ√(p_A p_B))². Homojenlik p-değeri küçükse iki arka uç farklı dağılımlar üretmektedir.")
    rows = [c.__dict__ for c in rep.circuits]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    labels = [c.label for c in rep.circuits]
    if labels:
        lab = st.selectbox("Devre histogramı", labels, key="cmp_hist")
        ra, rb = result.record(lab), res_b.record(lab)
        st.plotly_chart(comparison_histogram(ra.counts, rb.counts, rep.backend_a, rep.backend_b, ra.theory, f"{lab}"), width="stretch")
    st.markdown("**Metrik farkları**")
    st.dataframe(pd.DataFrame(rep.metric_deltas).astype(str), width="stretch", hide_index=True)
    verdict_box(res_b.analysis.hypothesis)
    st.download_button("Karşılaştırma raporu (JSON)", json.dumps(rep.to_dict(), ensure_ascii=False, indent=2, default=str), f"karsilastirma_{result.run_id}_{res_b.run_id}.json", "application/json")
    st.download_button("B tarafı sonuçları (ZIP)", bundle_zip(res_b), f"{res_b.experiment_id}_{res_b.run_id}.zip", "application/zip")


def export_tab(result):
    if result is None:
        st.info("Önce bir deney çalıştırın.")
    else:
        st.markdown(
            f"**Koşu kimliği:** `{result.run_id}` · **Parametre parmak izi (SHA-256):** `{result.config.fingerprint()[:16]}…` · "
            f"**Tohum:** `{result.config.seed}` · **Arka uç:** `{result.backend['name']}`"
        )
        c1, c2, c3 = st.columns(3)
        c1.download_button("📦 Tüm paket (ZIP)", bundle_zip(result), f"{result.experiment_id}_{result.run_id}.zip", "application/zip", type="primary")
        c2.download_button("result.json", result_to_json(result), f"{result.experiment_id}_{result.run_id}_result.json", "application/json")
        c3.download_button("config.json (parametreler)", json.dumps({"config": result.config.to_dict(), "fingerprint": result.config.fingerprint()}, ensure_ascii=False, indent=2), f"{result.experiment_id}_{result.run_id}_config.json", "application/json")
        c1.download_button("counts.csv", counts_to_csv(result), f"{result.experiment_id}_{result.run_id}_counts.csv", "text/csv")
        c2.download_button("metrics.csv", metrics_to_csv(result), f"{result.experiment_id}_{result.run_id}_metrics.csv", "text/csv")
        sc = series_to_csv(result)
        if sc:
            c3.download_button("series.csv", sc, f"{result.experiment_id}_{result.run_id}_series.csv", "text/csv")
        for name in result.analysis.tables:
            st.download_button(f"table_{name}.csv", table_to_csv(result, name), f"{result.experiment_id}_{result.run_id}_{name}.csv", "text/csv", key=f"dl_{name}")
        if st.button("💾 Sunucuda data/runs klasörüne kaydet"):
            path = save_run(result, DATA_DIR / "runs")
            st.success(f"Kaydedildi: {path}")
        with st.expander("Kaydedilen parametreler (config.json)"):
            st.code(result.config.to_json(), language="json")
    st.divider()
    st.markdown("**Kaydedilmiş bir deneyi yeniden üret** — `config.json` ya da `result.json` yükleyin; aynı tohumla simülatör sonuçları birebir tekrarlanır.")
    up = st.file_uploader("Yapılandırma dosyası", type=["json"], key="replay_upload")
    if up is not None and st.button("🔁 Yeniden koştur"):
        tmp = DATA_DIR / "_replay.json"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(up.getvalue())
        try:
            cfg = load_config(tmp)
            exp = get_experiment(cfg.experiment_id)
            with st.spinner("Yeniden koşturuluyor…"):
                st.session_state.result = exp.run(cfg, create_backend("aer", noise=cfg.noise))
            saved = json.loads(up.getvalue())
            if "circuits" in saved:
                old = {c["label"]: c["counts"] for c in saved["circuits"]}
                same = all(old.get(r.label) == r.counts for r in st.session_state.result.records)
                (st.success if same else st.warning)("Sayımlar kayıtla birebir aynı ✓" if same else "Sayımlar farklı (yazılım sürümü ya da tohum farkı olabilir).")
            st.info("Yeniden koşturulan sonuç ekranda gösteriliyor (kenar çubuğu ayarları değişmedi).")
        except Exception as exc:
            st.error(f"Yeniden koşturma başarısız: {exc}")
        finally:
            tmp.unlink(missing_ok=True)


def philosophy_tab(result, eid):
    st.warning(f"**{NOTE_KIND}.** {DISCLAIMER}", icon="🧭")
    store = note_store()
    left, right = st.columns([1, 1])
    with left:
        st.subheader("Kavramlar")
        for c in CONCEPTS.values():
            with st.expander(f"{c.name} — {c.classical_term}"):
                st.markdown(c.definition)
                st.markdown("**Kuantum bağlamında araştırma soruları (yorum):**")
                for q in c.quantum_questions:
                    st.markdown(f"- {q}")
                st.markdown("**Klasik kaynaklar:** " + "; ".join(c.sources))
                if c.caution:
                    st.caption(f"⚠️ {c.caution}")
        st.subheader("Bu deney için araştırma yönlendirmeleri")
        for p in prompts_for(eid):
            st.markdown(f"- **{p.concept.name}:** {p.question}")

    with right:
        st.subheader("Yeni araştırma notu")
        with st.form("note_form", clear_on_submit=True):
            title = st.text_input("Başlık")
            concepts = st.multiselect("Kavramlar", list(CONCEPTS), format_func=lambda k: CONCEPTS[k].name, placeholder="Kavram seçin")
            c1, c2 = st.columns(2)
            status = c1.selectbox("Epistemik statü", EPISTEMIC_STATUSES)
            interp = c2.selectbox("Yorum çerçevesi", INTERPRETATIONS)
            body = st.text_area("Felsefi yorum / argüman", height=180)
            counter = st.text_area("Karşı argümanlar ve sınırlılıklar", height=80)
            refs = st.text_area("Kaynaklar (her satıra bir kaynak)", height=70)
            link = st.checkbox("Son deney koşusuna atıf yap (salt-okunur alıntı)", value=result is not None, disabled=result is None)
            submitted = st.form_submit_button("Notu kaydet")
        if submitted:
            try:
                note = PhilosophicalNote(
                    title=title, body=body, concepts=concepts, epistemic_status=status, interpretation=interp,
                    experiment_id=eid, counterarguments=counter,
                    references=[r.strip() for r in refs.splitlines() if r.strip()],
                    physical_reference=reference_from_result(result) if (link and result is not None) else None,
                )
                store.add(note)
                st.success("Not kaydedildi (ayrı dosya: philosophy_notes.json).")
            except NoteError as exc:
                st.error(str(exc))

    st.divider()
    st.subheader(f"Notlar ({len(store)})")
    f1, f2 = st.columns(2)
    fc = f1.selectbox("Kavrama göre süz", [""] + list(CONCEPTS), format_func=lambda k: CONCEPTS[k].name if k else "tümü", key="nf_c")
    fe = f2.selectbox("Deneye göre süz", [""] + list(EXPERIMENTS), format_func=lambda k: EXPERIMENTS[k].title if k else "tümü", key="nf_e")
    for n in reversed(store.list(concept=fc or None, experiment_id=fe or None)):
        with st.container(border=True):
            st.markdown(f"#### {n.title}")
            st.caption(f"{NOTE_KIND} · {', '.join(CONCEPTS[c].name for c in n.concepts)} · {n.epistemic_status} · {n.interpretation} · {n.created_at}")
            if n.physical_reference:
                r = n.physical_reference
                st.info(
                    f"**Atıf yapılan fiziksel sonuç (salt-okunur alıntı)** — `{r.experiment_id}` / koşu `{r.run_id}` / {r.backend}\n\n"
                    f"Hipotez kararı: **{r.hypothesis_verdict}** — {r.hypothesis_evidence}"
                )
            st.markdown("**Yorum:**")
            st.markdown(n.body)
            if n.counterarguments:
                st.markdown(f"**Karşı argümanlar:** {n.counterarguments}")
            if n.references:
                st.markdown("**Kaynaklar:** " + "; ".join(n.references))
            if st.button("Sil", key=f"del_{n.id}"):
                store.delete(n.id)
                st.rerun()
    if len(store):
        c1, c2, c3 = st.columns(3)
        c1.download_button("Notlar (Markdown)", store.export_markdown(), "felsefi_notlar.md", "text/markdown")
        c2.download_button("Notlar (JSON)", store.export_json(), "felsefi_notlar.json", "application/json")
        c3.download_button("Notlar (CSV)", store.export_csv(), "felsefi_notlar.csv", "text/csv")


# ----------------------------------------------------------------------
# Ana sayfa
# ----------------------------------------------------------------------
def main():
    cfg, backend_choice = sidebar_config()
    eid = st.session_state.get("eid", next(iter(EXPERIMENTS)))
    exp = get_experiment(eid)

    st.title("Kuantum Ontolojisi Araştırma Laboratuvarı")
    st.caption(f"qlab {__version__} · Qiskit + Aer + QuTiP · 1–10 qubit · fiziksel sonuçlar ile felsefi yorumlar ayrı tutulur")

    run = st.sidebar.button("▶️ Deneyi çalıştır", type="primary", width="stretch", disabled=cfg is None)
    if run and cfg is not None:
        try:
            with st.spinner(f"{exp.title} çalışıyor…"):
                backend = create_backend(backend_choice["key"], **backend_choice["kwargs"])
                st.session_state.result = exp.run(cfg, backend)
                st.session_state.pop("result_b", None)
        except Exception as exc:
            st.error(f"Deney çalıştırılamadı: {exc}")

    result = st.session_state.get("result")
    if result is not None and result.experiment_id != eid:
        st.info(f"Gösterilen son sonuç **{result.title}** deneyine ait. Seçili deney için ▶️ ile yeni koşu başlatın.")

    st.header(exp.title)
    preview_cfg = cfg if cfg is not None else exp.default_config()
    tabs = st.tabs(["📐 Matematiksel açıklama", "🔬 Araştırma hipotezi", "📊 Deney sonucu", "⚛️ Fiziksel çıkarımlar",
                    "🖥️ Simülatör ↔ Donanım", "💾 Dışa aktarım", "🧭 Felsefi değerlendirme"])
    shown = result if (result is not None and result.experiment_id == eid) else None
    with tabs[0]:
        st.markdown((shown.mathematics if shown else exp.mathematics(preview_cfg)))
    with tabs[1]:
        st.markdown(shown.hypothesis_text if shown else exp.hypothesis(preview_cfg))
        if shown:
            verdict_box(shown.analysis.hypothesis)
    with tabs[2]:
        if shown is None:
            st.info("Kenar çubuğundan parametreleri seçip **▶️ Deneyi çalıştır** düğmesine basın.")
        else:
            verdict_box(shown.analysis.hypothesis)
            st.markdown(f"**Özet.** {shown.analysis.summary}")
            st.caption(f"Arka uç: `{shown.backend['name']}` · süre {shown.duration_s:.2f} sn · koşu `{shown.run_id}` · {shown.created_at}")
            for w in shown.warnings:
                st.warning(w)
            with st.expander("Metrikler", expanded=False):
                st.dataframe(metrics_frame(shown.metrics), width="stretch", hide_index=True)
            show_visuals(shown)
    with tabs[3]:
        if shown is None:
            st.info("Fiziksel çıkarımlar deney çalıştırıldıktan sonra, ölçülen verilere dayanarak üretilir.")
        else:
            st.markdown("Aşağıdaki çıkarımlar **yalnızca** bu koşunun ölçüm verisine ve standart kuantum kuramına dayanır.")
            for i, inf in enumerate(shown.analysis.inferences, 1):
                st.markdown(f"{i}. {inf}")
    with tabs[4]:
        comparison_tab(shown, cfg)
    with tabs[5]:
        export_tab(shown)
    with tabs[6]:
        philosophy_tab(shown, eid)


main()
