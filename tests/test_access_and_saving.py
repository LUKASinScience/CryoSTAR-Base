import asyncio
import os
import time

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from cryostarbase import core
from cryostarbase.models import ProjectConfig
from cryostarbase.scripts import aretomo3_batch
from cryostarbase.server import create_app


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))  # project registry lives in ~
    monkeypatch.setattr(core, "_project_dir_cache", {})
    return create_app(str(tmp_path), token="secret", hosts={"testserver"})


def test_only_the_start_url_gives_access(app):
    client = TestClient(app)
    assert client.get("/api/health").status_code == 403
    assert client.get("/?token=wrong").status_code == 403
    with pytest.raises(WebSocketDisconnect), client.websocket_connect("/api/scripts/ws/run") as ws:
        ws.receive_json()
    assert client.get("/?token=secret").status_code == 200  # redirected, cookie set
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/health", headers={"host": "evil.example"}).status_code == 403


def test_saving_a_copied_project_leaves_the_original(tmp_path):
    for name in ("orig", "copy"):
        (tmp_path / name).mkdir()
    cfg = ProjectConfig(project_name="a", project_dir=tmp_path / "orig", voltage=300)
    cfg.save()
    (tmp_path / "copy/cryostarbase.json").write_text((tmp_path / "orig/cryostarbase.json").read_text())
    before = (tmp_path / "orig/cryostarbase.json").read_text()
    copy = ProjectConfig.load(tmp_path / "copy")
    copy.voltage = 200
    copy.save()
    assert (tmp_path / "orig/cryostarbase.json").read_text() == before
    assert ProjectConfig.load(tmp_path / "copy").voltage == 200
    assert not list((tmp_path / "copy").glob(".*.tmp"))


def test_cancel_also_stops_child_processes(tmp_path, monkeypatch):
    runner = core.runner
    monkeypatch.setattr(runner, "_check", lambda cmd: None)

    async def scenario():
        task = asyncio.ensure_future(runner.run("sleep 30 & echo $!; wait", str(tmp_path)))
        for _ in range(100):
            await asyncio.sleep(0.05)
            running = [r for r in runner._runs.values() if r.cwd == str(tmp_path) and r.stdout]
            if running:
                break
        await runner.cancel(running[0].id)
        return await task

    job = asyncio.run(scenario())
    time.sleep(0.2)
    with pytest.raises(ProcessLookupError):
        os.kill(int(job.stdout[0]), 0)
    assert job.status.value == "cancelled"


def test_aretomo3_command_and_failed_runs(tmp_path, monkeypatch):
    for f in ("gain.mrc", "ts_1.mrc.mdoc"):
        (tmp_path / f).write_text("x")
    calls = tmp_path / "calls"
    fake = tmp_path / "AreTomo3"
    fake.write_text(f'#!/bin/sh\necho "$@" >> {calls}\ncase "$*" in *-InPrefix*) exit 7;; esac\necho AreTomo3 usage >&2\n')
    fake.chmod(0o755)
    monkeypatch.setattr("sys.argv", ["x", "--aretomo3", str(fake), "--mdocs_dir", str(tmp_path),
                                     "--gain", "gain.mrc", "--angpix", "1", "--volz", "10", "--alignz", "10"])
    with pytest.raises(SystemExit) as exit_:
        aretomo3_batch.main()
    assert exit_.value.code == 1
    assert f"-InPrefix {tmp_path}/ts_1.mrc.mdoc -InSuffix mdoc" in calls.read_text()
