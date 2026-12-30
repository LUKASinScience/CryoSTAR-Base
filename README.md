<div align="center">

<img src="docs/assets/logo.svg" width="120" height="120" alt="CryoSTAR-Base logo">

# CryoSTAR-Base

**A unified GUI for cryo-ET data processing: from raw frames to subtomogram averaging.**

![version](https://img.shields.io/badge/version-0.6.0-blue)
![python](https://img.shields.io/badge/python-%E2%89%A53.9-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[![Open the guide](https://img.shields.io/badge/%F0%9F%93%96_Open_the_guide-2563eb?style=for-the-badge)](https://lukasinscience.github.io/CryoSTAR-Base/)

[Install](INSTALL.md) · [Changelog](CHANGELOG.md) · [Architecture](docs/architecture.md) · [Cite](CITATION.cff)

<img src="docs/assets/screenshots/overview.png" width="100%" alt="CryoSTAR-Base project overview">

</div>

- **One workflow:** AreTomo3, WarpTools, PyTom template matching and RELION subtomogram averaging in the browser
- **Enter parameters once:** MDOC import and one project config pre-fill the Job Builder
- **Know what ran:** every job is logged with its exact command, output and timestamp
- **Several targets side by side:** each project has its own config, job history and Lab Notebook
- **Run unattended:** GPU-aware or sequential job queue

| | |
|---|---|
| <img src="docs/assets/screenshots/job-builder.png" alt="Job Builder panel"><br>Job Builder | <img src="docs/assets/screenshots/mdoc-autofill.png" alt="Tomo tab with MDOC autofill"><br>MDOC autofill |
| <img src="docs/assets/screenshots/pytom.png" alt="PyTom template matching pipeline"><br>Template matching | <img src="docs/assets/screenshots/relion-sta-calculators.png" alt="RELION calculators"><br>RELION calculators |

## Quick start

Needs Python 3.9 or newer.

```bash
git clone https://github.com/LUKASinScience/CryoSTAR-Base.git
cd CryoSTAR-Base
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cryostarbase -d /path_example/data    # then open the address it prints (with ?token=...)
```

Then click **+ New Project**, fill the **Tomo** tab (or import an MDOC), set up the **WarpTools** environment and run your jobs. Cluster install and troubleshooting: [INSTALL.md](INSTALL.md).

<details>
<summary><b>External tools (install separately)</b></summary>

CryoSTAR-Base is an orchestrator: it drives these tools, it does not ship them.

- Standard pipeline: [WarpTools](https://warpem.github.io/warp/), [IMOD](https://bio3d.colorado.edu/imod/), [PyTom](https://github.com/SBC-Utrecht/PyTom), [RELION](https://relion.readthedocs.io)
- Optional: [AreTomo3](https://msg.ucsf.edu/software) (alternative to IMOD's eTomo alignment), Miss Alignment (alignment refinement)
- Optional: [reliontree](https://github.com/LUKASinScience/reliontree) job-tree viewer

</details>

<details>
<summary><b>Security</b></summary>

The server binds to `127.0.0.1` by default. It runs commands by design. Only the address printed at start (with its `?token=...` key, new at every start) can use it, so other programs and users on the same computer cannot. Do not share that address, and do not expose the server on a shared network (`--host 0.0.0.0`); use an SSH tunnel or a proxy. Details: [security notes](docs/architecture.md#security-notes).

</details>

## License and authors

MIT, see [LICENSE](LICENSE). By Lukas W. Bauer und Claude, 2026.

Acknowledgments: PyTom, RELION, Warp, and AreTomo3 developers.
