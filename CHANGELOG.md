# Changelog

## Unreleased

- **Changed:** open the app with the full address printed at start (`http://127.0.0.1:8787/?token=...`); it changes at every start
- Names, file names and notes are always shown as plain text
- Saving a copied or moved project writes into that copy; project, job and notebook files are written in one step
- Cancelling a job also stops the processes it started, and it stays marked as cancelled
- AreTomo3 batch: passes each MDOC with `-InPrefix`/`-InSuffix` and reports failed runs as failed (tried with a real AreTomo3 on a cluster)

## 0.6.0

- **Security:** the script WebSocket and the API only accept the app's own origin; before, any website open in the browser could run commands while the app was running
- Fixes for data loss in projects and jobs
- `--export-record` writes a run record that LaBook can open
- New guide at https://lukasinscience.github.io/CryoSTAR-Base/, shorter README

- Optional **job tree viewer**: a "Job tree (reliontree)" card in the py2rely tab starts a read-only [reliontree](https://github.com/LUKASinScience/reliontree) view of the selected RELION directory (`/api/reliontree/start|stop|status`). The command is fixed (`reliontree` from PATH), the project must be inside the workspace, the viewer listens on 127.0.0.1 only.
- Documentation, screenshots and bug fixes made since the initial public release (see `git log v0.5.0..`).

## 0.5.0 — Initial Release

Web-based project management and analysis pipeline for cryo-electron tomography, integrating AreTomo3, WarpTools, PyTom template matching, and RELION subtomogram averaging into a unified workflow.

- Multi-project workspace with per-project `cryostarbase.json` config and automatic parameter flow into every job
- Job Builder with color-coded categories, live command preview, and auto-fill from project config
- MDOC autofill for microscope/session metadata
- Job Queue with GPU-aware scheduling
- Lab Notebook with auto-documented history and Markdown/PDF export
- Data server (network share) browsing alongside the local filesystem
- Miss Alignment self-supervised alignment refinement
- RELION STA calculators (T, K, angular sampling) and general-purpose unit/STAR/MRC validation calculators
