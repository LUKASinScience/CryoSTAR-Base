# Projects and setup

## Project Structure

Every project lives in a folder inside your workspace:

```
workspace/
  ribosomes_example_base/
    cryostarbase.json          ← all project parameters (the source of truth)
    notes.md                   ← Lab Notebook, auto-updated
    cryostarbase/
      jobs/                    ← one .log file per job with command + output
    inspect_bad_tilts.json     ← manual bad tilt marks from Inspect Data tab
    inspect_selections.json    ← tomogram selections for Miss Alignment
    selected_stacks.txt        ← filtered stack list for WarpTools import

  preprocessing_root/          ← set in Setup → Preprocessing tab
    mdocs/                     ← original MDOC files
    mdocs_pretilt/             ← pretilt-corrected MDOCs (FIB-lamella)
    frames/                    ← raw movie frames (.tif / .eer)
    warptools/                 ← WarpTools working directory
      warp_frameseries/        ← motion-corrected frame averages
      warp_tiltseries/         ← tilt series data
        TS_NAME.xml            ← per-TS WarpTools config (UseTilt, CTF, etc.)
        TS_NAME.mrc            ← tilt stack (inspectable in Inspect Data tab)
        tiltstack/
          TS_NAME/             ← ts_etomo_patches output
            taSolution.log     ← eTomo alignment quality
            TS_NAME.xf / .tlt
        reconstruction/        ← reconstructed tomograms
      import_alignments/
        TS_NAME/               ← collected .xf/.tlt for ts_import_alignments
      warp_tiltseries.settings
    _pytom/                    ← PyTom template matching
      xml/                     ← WarpTools XML copies for PyTom
      template/                ← template .mrc
      mask/                    ← mask .mrc
      results/                 ← *_job.json, *_scores.mrc, *_particles.star
      slabified/               ← tomogram masks from slabify
```

## The Project Wizard — Setup Tabs

Open a project and click through the setup tabs in the left panel. **Each tab writes to `cryostarbase.json`** and enables automatic parameter pre-filling in the Job Builder.

| Tab | What you set | Feeds into |
|-----|-------------|------------|
| **Tomo** | Raw pixel size, binning, dimensions, voltage | All jobs with `angpix`, `--diameter`, PyTom voxel size |
| **Sample** | Particle diameter, box size, symmetry | PyTom mask/template, RELION parameters |
| **Preprocessing** | mdocs_dir, warptools_dir, gain reference | All import and preprocessing jobs |
| **Software** | Module load commands for each tool | Job activation commands |
| **Computing** | GPU IDs, SLURM partition, memory | Job builder compute fields |

**Rule:** Fill the tabs *before* running your first job. The checkmarks (✓) in the tab headers confirm that required fields are saved.

## MDOC Autofill — The Efficiency Superpower

One MDOC file contains most of your microscope session parameters. In the **Tomo tab**, click **Import MDOC** to parse a `.mdoc` file and automatically fill:

| MDOC field | → Config field | Used in |
|-----------|----------------|---------|
| `PixelSpacing` | `raw_pixel_size` | All angpix fields, PyTom voxel size |
| `Voltage` | `voltage` | WarpTools CTF, RELION |
| `ExposureDose` per section | `dose_per_tilt` | `ts_import --tilt_exposure`, RELION dose weighting |
| `FrameDosesAndNumbers` | `dose_per_tilt` | Fallback if ExposureDose = 0 |
| `DoseRate` + `ExposureTime` | `dose_per_tilt` | Fallback — `DoseRate × ExposureTime / PixelSpacing²` |
| `TiltAngle` range | `tilt_min`, `tilt_max`, `n_tilts` | ts_etomo_patches, documentation |
| `NumSubFrames` | `frames_per_tilt` | alignframes, `--m_grid 1x1xN` |
| `Magnification` | `magnification` | Documentation |
| `FilterSlitAndLoss` | `energy_filter_slit` | Documentation |
| `TargetDefocus` | `target_defocus` | Documentation |
| `SpotSize` | `spot_size` | Documentation |
| `CountsPerElectron` | `counts_per_electron` | Camera calibration reference |
| `T` (scope name) | `microscope` | Lab Notebook |
| `DateTime` | `collection_date` | Lab Notebook |

**Dose calculation — three-source fallback chain:**

1. `ExposureDose` per section (already in e⁻/Å²) — preferred, directly from SerialEM
2. `FrameDosesAndNumbers` × `NumSubFrames` (e⁻/Å²/frame × N frames)
3. `DoseRate [e⁻/px²/s] × ExposureTime [s] / PixelSpacing² [Å²/px²]` — fallback (ETH/ScopeM config)

The source used is shown in the success message after import. `total_dose` is auto-calculated as `dose_per_tilt × n_tilts`. The MDOC filename is stored in `mdoc_source` and shown under the Import button.

> ⚠ `raw_pixel_size` (e.g. 1.071 Å) vs `bin_pixel_size` (e.g. 10.71 Å): RELION calculators use raw, job parameters use binned. They are separate fields — do not mix them.

![CryoSTAR-Base Tomo tab with MDOC autofill](assets/screenshots/mdoc-autofill.png)

## Job Builder — How Autofill Works

Click **🔨 Job Builder** and select a job type. Many fields fill automatically from your project config.

Each job parameter has an optional `from_project` mapping. When you select a job, CryoSTAR-Base reads `cryostarbase.json` and fills the matched fields. Some values are derived:

- `tomo_suffix` = `_` + `bin_pixel_size` rounded to 2 decimal places + `Apx` (e.g. `_10.71Apx`)
- `pytom_voxel_size` = `bin_pixel_size` rounded to 2dp (matches WarpTools MRC header exactly)
- `warptools_tiltstack_dir` = `warptools_dir/warp_tiltseries/tiltstack`
- `pytom_results_dir` = `project_dir/_pytom/results`

Fields shown in green with "from project" are auto-filled. If a field is empty, the config value is not yet set — go to the relevant Setup tab and save.

> **Tomo dimensions:** X and Y fill automatically from MDOC import. Z must be set manually in the Tomo tab. Once Z is saved, all three dimensions prefill in the Job Builder (ts_reconstruct, Miss Alignment stack dimensions).

Here's a PyTom template matching job (`tm_single`) right after opening it — diameter, voxel size, symmetry, voltage, and Cs are already filled in from the project config, all marked `from project`:

![CryoSTAR-Base PyTom job auto-filled from project config](assets/screenshots/pytom-prefill.png)

## Data Server (Network Share)

If your data lives on a network file server instead of the local disk, CryoSTAR-Base can browse it directly in the browser — no manual mounting every session.

**What you need:** the network address of the share, in the format your IT/lab admin gives out for Windows-style network shares (this is also what most NAS devices and Samba-based Linux servers speak): `smb://<server-hostname>/<share-name>/`, e.g. `smb://path_example/share/`.

**One-time setup:**

1. Files tab → click **Server** pill
2. Enter the share address, e.g. `smb://path_example/share/`
3. Click **Save**
4. On the workstation (Linux, via GNOME's `gio`): `gio mount smb://path_example/share/`

The **📁 Local / 🌐 Server toggle** then appears in the topbar. Click to switch all file pickers (Job Builder, Pretilt Correction tab, etc.) between the local workstation and the mounted share. Preference is saved across sessions.

> Only this share format is supported right now (via Linux's GVFS/`gio mount`) — not other network filesystem protocols.
