import json
import zipfile
import io

import pytest

from qlab.backends import AerSimulatorBackend, ExternalCountsBackend
from qlab.comparison import compare_results
from qlab.config import NoiseSpec
from qlab.experiments import get_experiment
from qlab.export import bundle_files, bundle_zip, counts_to_csv, load_config, result_to_dict, result_to_json, save_run
from qlab.philosophy import CONCEPTS, NOTE_KIND, NoteError, NoteStore, PhilosophicalNote, prompts_for, reference_from_result


@pytest.fixture(scope="module")
def bell_result():
    exp = get_experiment("bell")
    return exp.run(exp.default_config(2), AerSimulatorBackend())


def test_json_export_is_complete_and_valid(bell_result):
    d = json.loads(result_to_json(bell_result))
    assert d["schema"].startswith("qlab-result")
    assert d["reproducibility"]["config_fingerprint_sha256"] == bell_result.config.fingerprint()
    assert {"qiskit", "qiskit-aer", "qutip", "numpy"} <= set(d["reproducibility"]["software"])
    assert set(d["sections"]) >= {"mathematics", "hypothesis", "result_summary", "hypothesis_outcome", "physical_inferences"}
    assert all(c["qasm3"].startswith("OPENQASM 3") for c in d["circuits"])
    assert d["states"][0]["density_matrix"]["real"]


def test_result_never_contains_philosophy(bell_result):
    text = result_to_json(bell_result).lower()
    for word in ("felsefi", "bilkuvve", "müreccih", "philosoph"):
        assert word not in text


def test_csv_and_zip(bell_result):
    csv_text = counts_to_csv(bell_result)
    header = csv_text.splitlines()[0]
    assert header == "run_id,experiment,backend,circuit,outcome,counts,shots,empirical_prob,theory_prob"
    files = bundle_files(bell_result)
    assert {"config.json", "result.json", "counts.csv", "metrics.csv", "series.csv", "table_korelasyonlar.csv"} <= set(files)
    z = zipfile.ZipFile(io.BytesIO(bundle_zip(bell_result)))
    assert len(z.namelist()) == len(files)


def test_save_and_replay_reproduces_counts(bell_result, tmp_path):
    folder = save_run(bell_result, tmp_path)
    for src in ("config.json", "result.json"):
        cfg = load_config(folder / src)
        assert cfg == bell_result.config
    again = get_experiment(cfg.experiment_id).run(cfg, AerSimulatorBackend(cfg.noise))
    assert [r.counts for r in again.records] == [r.counts for r in bell_result.records]


def test_large_states_not_dumped():
    exp = get_experiment("superposition")
    cfg = exp.default_config(7)
    cfg.params["tomography"] = False
    d = result_to_dict(exp.run(cfg, AerSimulatorBackend()))
    assert isinstance(d["states"][0]["density_matrix"], str)


def test_compare_identical_and_noisy(bell_result):
    same = compare_results(bell_result, bell_result, strict=True)
    assert same.mean_tvd == 0 and same.mean_hellinger == pytest.approx(1)
    exp = get_experiment("bell")
    noisy = exp.run(bell_result.config, AerSimulatorBackend(NoiseSpec("depolarizing", 0.1)))
    rep = compare_results(bell_result, noisy, strict=True)
    assert rep.mean_tvd > 0.02
    assert any(d["metrik"] == "S (CHSH) — deney" for d in rep.metric_deltas)
    assert "TVD" in rep.summary()
    with pytest.raises(ValueError):
        compare_results(bell_result, get_experiment("zeno").run(get_experiment("zeno").default_config(1), AerSimulatorBackend()))


def test_external_counts_analyzed_identically(bell_result):
    counts = {r.label: r.counts for r in bell_result.records}
    ext = get_experiment("bell").run(bell_result.config, ExternalCountsBackend(counts))
    assert ext.metrics["S (CHSH) — deney"] == bell_result.metrics["S (CHSH) — deney"]
    assert ext.backend["is_hardware"] is True


# --- felsefe ------------------------------------------------------------
def test_concepts_and_prompts():
    assert set(CONCEPTS) == {"imkan", "bilkuvve", "bilfiil", "mureccih", "nedensellik"}
    for eid in ("superposition", "interference", "pure_vs_mixed", "entanglement", "bell", "decoherence", "delayed_choice", "zeno"):
        assert prompts_for(eid)


def test_note_store_crud_and_separation(bell_result, tmp_path):
    before = json.dumps(result_to_dict(bell_result), sort_keys=True)
    store = NoteStore(tmp_path / "notes.json")
    ref = reference_from_result(bell_result)
    note = store.add(PhilosophicalNote("Müreccih ve Bell", "Yerel müreccih dışlanır mı?", ["mureccih", "nedensellik"],
                                       experiment_id="bell", physical_reference=ref, references=["Gazzâlî, Tehâfüt"]))
    # alıntı kopyadır; değiştirmek sonucu etkilemez
    note.physical_reference.key_metrics["S (CHSH) — deney"] = -999
    assert bell_result.metrics["S (CHSH) — deney"] != -999
    assert json.dumps(result_to_dict(bell_result), sort_keys=True) == before

    reloaded = NoteStore(tmp_path / "notes.json")
    assert len(reloaded) == 1
    n = reloaded.get(note.id)
    assert n.kind == NOTE_KIND and n.physical_reference.run_id == bell_result.run_id
    reloaded.update(n.id, body="Güncellendi")
    assert reloaded.get(n.id).body == "Güncellendi"
    with pytest.raises(NoteError):
        reloaded.update(n.id, kind="fizik")
    with pytest.raises(NoteError):
        reloaded.update(n.id, physical_reference=None)
    assert reloaded.list(concept="mureccih") and not reloaded.list(concept="bilkuvve")
    md = reloaded.export_markdown()
    assert NOTE_KIND in md and "salt-okunur alıntı" in md
    assert "Müreccih ve Bell" in reloaded.export_csv()
    assert json.loads(reloaded.export_json())["kind"] == NOTE_KIND
    reloaded.delete(n.id)
    assert len(NoteStore(tmp_path / "notes.json")) == 0


@pytest.mark.parametrize("kw", [{"title": ""}, {"body": " "}, {"concepts": []}, {"concepts": ["yok"]},
                                {"epistemic_status": "kesin"}, {"interpretation": "xyz"}])
def test_note_validation(kw):
    base = dict(title="t", body="b", concepts=["imkan"])
    base.update(kw)
    with pytest.raises(NoteError):
        PhilosophicalNote(**base).validate()
