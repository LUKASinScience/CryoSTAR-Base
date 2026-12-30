# Architecture

How CryoSTAR-Base is put together. Derived from the code in `cryostarbase/` (v0.6.1).

```mermaid
flowchart LR
    B[Browser UI<br/>frontend/index.html + js/*.js] -- HTTP /api/* --> S[server.py<br/>FastAPI app]
    B -- WebSocket /api/scripts/ws/run --> S
    S --> C[core.py<br/>projects, jobs, workflows, files, STAR parsing]
    S --> M[models.py<br/>Pydantic models]
    S -- subprocess --> X[scripts/*.py<br/>bundled helper scripts]
    S -- subprocess --> T[External tools<br/>AreTomo3, WarpTools, PyTom, RELION]
    C <--> D[(Project folder<br/>cryostarbase.json, cryostarbase/jobs, cryostarbase/workflows, notes.md)]
    S -. optional, thread .-> R[reliontree<br/>read-only job-tree view]
```

## Layers

| Layer | File | Role |
|---|---|---|
| CLI | `cli.py` | `cryostarbase -d <dir> -p 8787`: checks the port (`--kill-port`, otherwise tries the next free one), creates the app, starts uvicorn on `127.0.0.1` by default. |
| HTTP API | `server.py` | `create_app(workspace_dir)` returns the FastAPI app. About 100 routes under `/api/`, mostly `projects`, `inspect`, `scripts`, `files`, `queue`, `preliproc`, `dashboard`. One WebSocket (`/api/scripts/ws/run`) streams script output. |
| Logic | `core.py` | Project discovery and registry, job and workflow records, notes, file listing and reading (`_safe()` path guard), STAR file parsing, system and GPU resources. |
| Data models | `models.py` | Pydantic models: `WorkspaceConfig`, `ProjectConfig`, `JobRecord`, `WorkflowRecord`, request bodies, `JobStatus`. |
| Frontend | `frontend/` | Static files served by the app; no build step. One JS file per tab (`jobs.js`, `analysis.js`, `aretomo.js`, `jobtree.js`, ...). |
| Scripts | `scripts/` | Helpers started as subprocesses: AreTomo3 batch, Warp XML extraction, template-matching loop and analysis, RELION class analysis, mod-to-star conversion and others. |

## Where state lives

No database. Everything is plain files:

- `<project>/cryostarbase.json`: project configuration (`ProjectConfig`).
- `<project>/cryostarbase/jobs/J*.json`: one file per job (plus `J*.log` with its output).
- `<project>/cryostarbase/workflows/WF*.json`: one per workflow.
- `<project>/notes.md`: notebook, appended automatically on actions.
- `~/.cryostar_base_projects.json`: registry of known project folders across sessions.

## Request flow (running a job)

1. The browser posts a run request (`RunRequest` / `RunJobRequest`).
2. The command is built by the frontend (WebSocket and `/api/scripts/run`) or by `core.build_command` (`/api/jobs/run`, queue, workflows); `core.create_job` writes a `J*.json` record.
3. The command runs as a subprocess; output goes to the browser over the WebSocket or into log files.
4. `core.update_job` records status changes; the dashboard routes parse outputs for display.

## Security notes

- Binds to `127.0.0.1` by default; every request needs the key from the start address (`?token=...`, a cookie after the first visit) and a matching `Host` header. Do not expose it on a shared network without a tunnel or proxy; with `--host 0.0.0.0` the host check is skipped.
- Browser requests whose `Origin` differs from `Host` are rejected (HTTP and WebSocket), so other websites cannot drive the app. This does not protect against DNS rebinding.
- Only some file routes (`browse`, `read`, `upload`, `check/*`) are confined to the workspace by `core._safe()`. The `inspect/*`, `preliproc/*`, `files/image` and `files/browse_free` routes accept any path the user can access.
- `/api/scripts/run` and the WebSocket run arbitrary commands by design (it is a local job launcher). The first-word allow list in `Runner._check` is not a security boundary (`bash` is on it).

## Optional: reliontree

If installed, `POST /api/reliontree/start` runs the read-only RELION job-tree viewer on `127.0.0.1` (a thread inside the process for reliontree 0.4.0+, otherwise a subprocess).

## Not covered

Internals of each bundled script and the exact JSON schema of `ProjectConfig` (see `models.py`).
