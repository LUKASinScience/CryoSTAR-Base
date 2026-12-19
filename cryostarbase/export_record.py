"""Project snapshot as a "labprov" schema_version 1 record (opened by LaBook's Provenance tab). stdlib only, read-only.

Only job ids, types, status, times, exit codes and file paths inside the project: no commands, parameters,
titles, notes, logs or file contents, because any of those can hold paths or secrets."""
import datetime
import json
from pathlib import Path


def _inside(name: str, root: Path):
    """`name` as a project-relative path, or None if it points outside the project."""
    try:
        return (root / name).resolve().relative_to(root).as_posix()
    except (ValueError, OSError):
        return None


def build_record(project_dir) -> dict:
    root = Path(project_dir).resolve()
    if not (root / "cryostarbase.json").is_file():
        raise ValueError(f"not a CryoSTAR-Base project (no cryostarbase.json): {project_dir}")
    jobs = []
    for f in sorted((root / "cryostarbase" / "jobs").glob("J*.json")):
        try:
            job = json.loads(f.read_text(encoding="utf-8"))
            jobs.append((f.stem, dict(job)))
        except (OSError, ValueError, TypeError):
            continue  # same as the job list in the GUI: unreadable job files are skipped
    entities, activities, links = {}, [], []

    def entity(path):
        entities[path] = {"id": "file:" + path, "path": path, "size": None, "sha256": None}
        return "file:" + path

    known = {jid for jid, _ in jobs}
    for jid, job in jobs:
        act = {"id": "job:" + jid, "type": str(job.get("job_type") or "other"), "status": str(job.get("status", "")),
               "software": "sw:cryostarbase", "params": {}}
        if job.get("exit_code") is not None:
            act["params"]["exit_code"] = job["exit_code"]
        for key, field in (("started", "started_at"), ("ended", "finished_at")):
            if job.get(field):
                act[key] = str(job[field])
        activities.append(act)
        # the job's own JSON file stands for "what this job produced", so parent_jobs become lineage links
        out = [entity(f"cryostarbase/jobs/{jid}.json")]
        for name in job.get("output_files") or []:
            rel = _inside(str(name), root)
            if rel:
                out.append(entity(rel))
        used = [entity(f"cryostarbase/jobs/{p}.json") for p in job.get("parent_jobs") or [] if p in known]
        links.append({"activity": act["id"], "used": sorted(set(used)), "generated": sorted(set(out))})
    return {"schema_version": 1, "kind": "labprov-record", "source": "cryostarbase",
            "created": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "software": [{"id": "sw:cryostarbase", "name": "CryoSTAR-Base", "version": None}],
            "entities": list(entities.values()), "activities": activities, "links": links}
