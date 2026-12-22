# CryoSTAR-Base

**A unified GUI for cryo-ET data processing: from raw frames to subtomogram averaging.**

Web-based project management and analysis pipeline for cryo-electron tomography. Integrates AreTomo3, WarpTools, PyTom template matching, and RELION subtomogram averaging into a unified workflow.

[Install](install.md){ .md-button .md-button--primary } [Interface](interface.md){ .md-button }

![CryoSTAR-Base project overview](assets/screenshots/overview.png)

## What is CryoSTAR-Base?

CryoSTAR-Base is a **browser-based project management and pipeline orchestrator** for cryo-ET. It does not replace WarpTools, PyTom, RELION, or IMOD — it connects them into a single interface with automatic parameter flow, job logging, and lab documentation.

**What is a "project"?** In practice, a project usually corresponds to one target — one complex or protein you're solving the structure of. Each project gets its own `cryostarbase.json` config, its own Job Builder history, and its own Lab Notebook, so you can track several targets from the same microscope session side by side without mixing up parameters between them.

**Preprocessing can be shared between projects.** Tilt-series preprocessing (WarpTools/AreTomo3) happens once per dataset, but you might template-match and refine several different targets out of that same dataset. Point multiple projects at the same `warptools_dir` and CryoSTAR-Base automatically detects and shows which projects share preprocessing — so you get a clear overview of what's built on the same raw data, instead of silently duplicating (or accidentally diverging) preprocessing across targets.

**Core philosophy:**

- One project = one `cryostarbase.json` config file that feeds all job parameters
- Every job run is logged with its exact command, output, and timestamp
- The Lab Notebook (`notes.md`) documents your work automatically
- Parameters entered once flow everywhere — no copy-pasting between terminals

## Features

- Multi-project workspace management
- Data collection metadata tracking
- AreTomo3 → WarpTools → PyTom → RELION pipeline
- Real-time job monitoring via WebSocket
- Jupyter-style analysis notebooks
- Light/Dark mode interface

## External Tools

CryoSTAR-Base is an orchestrator, not a replacement — it drives these tools, it doesn't ship them. Install them separately.

**Required for the standard pipeline:**

- [WarpTools](https://warpem.github.io/warp/) — preprocessing & CTF
- [IMOD](https://bio3d.colorado.edu/imod/) — eTomo patch-based tilt series alignment (`ts_etomo_patches`)
- [PyTom](https://github.com/SBC-Utrecht/PyTom) — template matching
- [RELION](https://relion.readthedocs.io) — subtomogram averaging

**Optional / alternative paths:**

- [AreTomo3](https://msg.ucsf.edu/software) — alternative to IMOD's eTomo alignment step
- Miss Alignment (bundled deep-learning refinement) — optional alignment refinement, not required for a first pass

## License

MIT — see [LICENSE](https://github.com/LUKASinScience/CryoSTAR-Base/blob/main/LICENSE).

## Authors

Lukas W. Bauer und Claude

## Acknowledgments

PyTom, RELION, Warp, and AreTomo3 developers

## More

- In-app handbook: the `?` Help button inside the app
- API reference: `/api/docs` while the server is running
- [Version history](https://github.com/LUKASinScience/CryoSTAR-Base/blob/main/CHANGELOG.md)
