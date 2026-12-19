import importlib.util
import json
from pathlib import Path

import pytest

from cryostarbase import cli

LABPROV = Path(__file__).resolve().parents[2] / "LaBook" / "backend" / "labprov" / "core.py"


def test_export_record_flag(tmp_path, monkeypatch, capsys):
    jobs = tmp_path / "cryostarbase" / "jobs"
    jobs.mkdir(parents=True)
    (tmp_path / "cryostarbase.json").write_text("{}")
    (jobs / "J001.json").write_text(json.dumps({
        "job_type": "import", "status": "completed", "working_dir": str(tmp_path), "command": "x --token=SECRET",
        "output_files": [str(tmp_path / "out" / "a.star"), "/elsewhere/b.mrc"]}))
    (jobs / "J002.json").write_text(json.dumps({"job_type": "pytom", "status": "failed", "parent_jobs": ["J001"]}))
    monkeypatch.setattr("sys.argv", ["cryostarbase", "--export-record", str(tmp_path)])
    cli.main()
    text = capsys.readouterr().out
    rec = json.loads(text)
    assert [a["status"] for a in rec["activities"]] == ["completed", "failed"]
    assert rec["links"][1]["used"] == ["file:cryostarbase/jobs/J001.json"]
    assert "file:out/a.star" in rec["links"][0]["generated"]
    assert str(tmp_path) not in text and "SECRET" not in text and "elsewhere" not in text
    assert not any(e["path"].startswith("/") for e in rec["entities"])
    if not LABPROV.is_file():
        pytest.skip("LaBook is not checked out next to this repo")
    spec = importlib.util.spec_from_file_location("labprov_core", LABPROV)
    labprov = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(labprov)
    assert labprov.validate(rec) == []
