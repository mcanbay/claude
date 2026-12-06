import json
from pathlib import Path

import pytest

from qlab.cli import main

ROOT = Path(__file__).resolve().parents[1]


def test_cli_list(capsys):
    assert main(["list"]) == 0
    assert "zeno" in capsys.readouterr().out


def test_cli_run_and_replay(tmp_path, capsys):
    assert main(["run", "interference", "-n", "1", "--shots", "512", "--param", "sweep_points=5", "--out", str(tmp_path)]) == 0
    folder = next(tmp_path.iterdir())
    assert (folder / "counts.csv").exists()
    assert json.loads((folder / "config.json").read_text())["config"]["params"]["sweep_points"] == 5
    assert main(["replay", str(folder / "config.json"), "--check"]) == 0
    assert "BİREBİR AYNI" in capsys.readouterr().out


@pytest.mark.slow
@pytest.mark.parametrize("eid", ["superposition", "entanglement", "decoherence", "delayed_choice"])
def test_streamlit_app_runs(eid, tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("QLAB_DATA_DIR", str(tmp_path))
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.run()
    assert not at.exception
    at.selectbox(key="eid").set_value(eid).run()
    [b for b in at.sidebar.button if "çalıştır" in b.label][0].click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert at.session_state["result"].experiment_id == eid
