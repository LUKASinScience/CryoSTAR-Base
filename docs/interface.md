# Interface and shortcuts

CryoSTAR-Base opens in your browser. The window has three zones: a **left sidebar**, a **center main area**, and a **right panel**.

### Left sidebar

The sidebar is always visible and contains:

- **Projects** — list of all projects in your workspace. Click to open. Active project is highlighted in blue.
- **Browse** — filesystem navigator. Navigate your workspace directly. Used by the Job Builder file picker (📁 browse buttons).
- **Jobs** — recent job list with status (✓ done, ✖ failed, ● running) and category badges (PREPROC, WARP, PYTOM, RELION).

### Center — Project bar

The bar at the top of the center area (visible when a project is open) contains, left to right:

- **☀ / 🌙** — light/dark mode toggle
- **Project name** and investigators
- **📁 path chip** — full absolute project path (monospace)
- **CPU/RAM or GPU chips** — live resource status. 🟢 free / 🟡 active / 🔴 busy. Hover for details.
- **📁 Local / 🌐 Server toggle** — switches the default browse root for all file pickers between the local workstation filesystem and the configured network share. Appears only when a data server is configured and mounted. Set the server URL once in the **Files tab → Server pill**.

The four buttons on the top right:

| Button | Icon | Function |
|--------|------|----------|
| Job Builder | `🔨` | Opens/closes the right panel with the job builder |
| Job Tree | `⧻` | Pipeline overview — shows all jobs run and their order |
| Queue | `≡` | Job queue panel — sliding in from the right |
| Help / Tutorial | `?` | Opens the in-app handbook |

### Center — Tabs

Two navigation rows below the project bar:

**Overview tabs** (first row): Notebook · Files · Inspect Data · Pretilt Correction · Pre-Processing · Tomo · Sample · Computing · Connect · People

**Workflow pills** (second row, shown when a workflow tab is active): Particles · WarpTools · RELION · py2rely · M · Miss Alignment · AreTomo3 · IsoNet · Ais

**Tabs** are for setup, documentation, and overview — they write to `cryostarbase.json`. **Pills** are pipeline-specific workflow views with Job Builder links and calculators. The Pre-Processing tab contains the WarpTools steps 1–9. The WarpTools pill is for particle export and unbinning.

**Tab status indicators:** Tomo ⚠, Sample ⚠, Computing ⚠ show if required fields are missing. The indicator turns to ✓ when all required fields are saved.

### Right panel — Job Builder

Opens when you click **🔨 Job Builder** or any **"Job Builder →"** button in a tab. Contains:

- **Job type list** — all jobs organized by category with color coding. Press `/` to search.
- **Parameter form** — auto-filled from your project config (`cryostarbase.json`). Fields marked `*` are required.
- **Command preview** — the exact command that will run.
- **▶ Run** — run directly via WebSocket (output streamed, job logged).
- **+ Queue** — add to the job queue instead of running immediately.

![CryoSTAR-Base Job Builder panel](assets/screenshots/job-builder.png)

### Job Builder categories

| Color | Category | Jobs |
|-------|----------|------|
| Orange | Import | ts_import, ts_import_alignments, pretilt_mdocs |
| Purple | WarpTools Pre-Processing | Steps 1–9 + Miss Alignment + Remove Skipped |
| Light blue | AreTomo3 Pre-Processing | aretomo3_batch, collect_alignments |
| Green | PyTom | extract_xml, slabify, create_mask, create_template, tm_batch, extract, merge_stars |
| Blue | RELION | Initial Model, Class3D, Refine3D, PostProcess, Subset, Mask |
| Purple (light) | M / MTools | create_population, create_source, refine, ctf_refine |
| Gray | Convert / Other | mod2star, recenter, custom command |

### GPU status indicators

| Status | Meaning |
|--------|---------|
| 🟢 Green | GPU free — no active processes |
| 🟡 Yellow | GPU active — process running, utilization > 0% |
| 🔴 Red | GPU busy — high utilization |

Hover over a GPU chip to see GPU name, VRAM used/total, and utilization percentage. Chips refresh every 5 seconds.

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `/` | Search job types in Job Builder |
| `+` | Open Job Builder |
| `Esc` | Close panel / cancel |
| `n` | Jump to Notebook tab |
| `b` | Browse files |
| `B` | Toggle bad tilt (Inspect Data tab) |
| `←` `→` | Previous / next tilt (Inspect Data) |
| `↑` `↓` | Previous / next tilt series (Inspect Data) |
