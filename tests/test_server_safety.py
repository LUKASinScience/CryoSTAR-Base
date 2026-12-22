import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from cryostarbase import core
from cryostarbase.server import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    for d in ("home", "ws"):
        (tmp_path / d).mkdir()
    monkeypatch.setenv("HOME", str(tmp_path / "home"))  # project registry lives in ~
    monkeypatch.setattr(core, "_project_dir_cache", {})
    return TestClient(create_app(str(tmp_path / "ws")))


def test_foreign_origin_is_rejected(client):
    evil = {"origin": "http://evil.example"}
    assert client.post("/api/scripts/run", json={"command": "ls"}, headers=evil).status_code == 403
    with pytest.raises(WebSocketDisconnect), client.websocket_connect("/api/scripts/ws/run", headers=evil) as ws:
        ws.receive_json()
    assert client.get("/api/health", headers={"origin": "http://testserver"}).status_code == 200


def test_upload_filename_cannot_leave_dest_dir(client, tmp_path):
    r = client.post("/api/files/upload", files={"file": ("../../x.txt", b"x")}, data={"dest_dir": "sub/d"})
    assert r.status_code == 200
    assert (tmp_path / "ws/sub/d/x.txt").exists() and not (tmp_path / "ws/x.txt").exists()


def test_job_routes_for_project_outside_workspace(client, tmp_path):
    client.post("/api/projects/create", json={"target_name": "a", "processing_dir": str(tmp_path / "other")})
    r = client.post("/api/scripts/run", json={"command": "ls", "project": "a_base", "working_dir": str(tmp_path)})
    base = "/api/projects/a_base/jobs/" + r.json()["job_id"]
    assert client.get(base).json()["status"] == "completed"
    assert client.get(base + "/log").status_code == 200
    assert client.post(base + "/note", json={"notes": "hi"}).json() == {"status": "ok"}
    wf = client.post("/api/projects/a_base/workflows", json={"name": "w"})
    assert wf.status_code == 200 and (tmp_path / "other/a_base/cryostarbase/workflows").glob("WF*.json")
    assert not (tmp_path / "ws/a_base").exists()


@pytest.mark.parametrize("route", ["export_selection", "import_filtered"])
def test_same_source_and_destination_keeps_the_file(client, tmp_path, route):
    f = tmp_path / "ts_1_000.mrc"
    f.write_text("raw data")
    (tmp_path / "sel.txt").write_text("ts_1\n")
    d = str(tmp_path)
    body = {"folder": d, "selected": [f.name], "output_dir": d,
            "source_dir": d, "dest_dir": d, "selection_file": str(tmp_path / "sel.txt")}
    assert client.post(f"/api/inspect/{route}", json=body).status_code == 200
    assert not f.is_symlink() and f.read_text() == "raw data"


def test_conda_prefix_keeps_quoted_arguments(client, tmp_path, monkeypatch):
    # a stand-in for conda that runs the command after "run -n ENV --no-capture-output"
    (tmp_path / "conda").write_text('#!/bin/sh\nshift 4\nexec "$@"\n')
    (tmp_path / "conda").chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:/usr/bin:/bin")
    r = client.post("/api/scripts/run", json={"command": "conda activate e && ls 'a  b'", "working_dir": str(tmp_path)})
    assert "a  b" in r.json()["stderr"]
