# Install and first project

--8<-- "INSTALL.md:3"

## Optional: RELION job-tree viewer

If [reliontree](https://github.com/LUKASinScience/reliontree) is installed (`pip install "git+https://github.com/LUKASinScience/reliontree"`),
CryoSTAR-Base can start it for a RELION project inside your workspace: `POST /api/reliontree/start`
with `{"relion_dir": "<project>/relion_sta/<dir>", "port": 8710}` (also `/api/reliontree/stop`, `GET /api/reliontree/status`).
With reliontree 0.4.0 or newer it runs inside the CryoSTAR-Base process (a background thread, no subprocess); older versions fall back to the `reliontree watch` executable. It is a read-only live view of the job tree on 127.0.0.1 only.

## Create the first project

```bash
cryostarbase -d /path_example/data
# then open the address it prints (with ?token=...)
```

1. Click **+ New Project**
2. Enter project name and directory
3. Configure **Tomo** tab (microscope, doses)
4. Set up **WarpTools** environment
5. Run preprocessing and template matching jobs

![CryoSTAR-Base New Project wizard](assets/screenshots/wizard.png)

## Command-Line Options

```bash
cryostarbase --help

  -d, --dir PATH             Workspace directory (default: current)
  -p, --port PORT            Server port (default: 8787)
  -H, --host HOST            Bind address (default: 127.0.0.1)
  --kill-port                Stop whatever uses the port before starting
  --export-record PROJECT    Print a provenance record (JSON) and exit
```

`cryostarbase --export-record path/to/project_base > record.json` prints a snapshot of the project as a
provenance record ("labprov", schema version 1) for LaBook's Provenance tab (from LaBook's next release), then exits without starting the server.
It holds job ids, types, status, times, exit codes and file paths inside the project. Commands, parameters, titles,
notes and logs are left out.
