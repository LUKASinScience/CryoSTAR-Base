# Preprocessing

## Preliminary Processing Workflow

For standard datasets, WarpTools handles motion correction and eTomo alignment automatically:

```
Optional: Pretilt Correction Tab → Pretilt MDOC correction
          (FIB-lamella only — corrects TiltAngle in MDOCs)

Job Builder:
  create_settings (fs) → fs_motion_and_ctf
  create_settings (ts) → ts_import
                         [--tilt_offset = pretilt_angle if FIB-lamella]
  ts_etomo_patches      ← eTomo patch tracking, fully automated
  ts_import_alignments  ← --alignments warp_tiltseries/tiltstack/
  warp_remove_skipped   ← reads taSolution.log from tiltstack/TS_NAME/
  ts_defocus_hand → ts_ctf → ts_reconstruct
```

For AreTomo3-based preprocessing, use `get_aretomo3_alignments.py` to collect
its `.xf`/`.tlt` output into the per-tilt-series folder structure that
`ts_import_alignments` expects, then continue with the same Job Builder chain.

## WarpTools Pipeline — Step by Step

| Step | Job | What it does | Output |
|------|-----|-------------|--------|
| 1 | `create_settings (fs)` | Frame series settings file | `warp_frameseries.settings` |
| 2 | `create_settings (ts)` | Tilt series settings file | `warp_tiltseries.settings` |
| 3 | `fs_motion_and_ctf` | Motion correction + CTF for all frames | `warp_frameseries/*.xml` |
| 4 | `ts_import` | Import MDOC metadata | `tomostar/*.tomostar` |
| 5 | `ts_etomo_patches` | Automated eTomo patch tracking | `tiltstack/TS_NAME/*.xf/.tlt/taSolution.log` |
| 6 | `ts_import_alignments` | Import alignment into WarpTools | Updated `warp_tiltseries/*.xml` |
| 7 | `warp_remove_skipped` | Set UseTilt=False for bad views | Updated `warp_tiltseries/*.xml` |
| 8 | `ts_defocus_hand` | Determine defocus handedness | Pass/fail check |
| 9 | `ts_ctf` | Per-tilt CTF estimation | `warp_tiltseries/*.xml` with CTF |
| 10 | `ts_reconstruct` | Reconstruct tomograms | `reconstruction/*.mrc` |

![CryoSTAR-Base WarpTools pill](assets/screenshots/warptools.png)

## Remove Skipped Views — Modes Explained

There are two separate jobs for removing bad tilts from WarpTools XMLs:

**Remove Skipped Views (eTomo)** — automatic, reads `taSolution.log` from eTomo alignment:

| Mode | How to use | When |
|------|-----------|------|
| **Standard** | Leave optional fields empty | After ts_import_alignments |
| **Reactivate all** | Check "Reactivate all tilts" | Before Miss Alignment (needs all tilts active); to undo |
| **Keep N lowest-exposure** | Set N tilts | Fast reconstructions; consistent subset |
| **Exclude high tilts** | Set max tilt angle | FIB-lamella where high-tilt images lose quality |

**Remove Bad Tilts (Inspect)** — manual, reads `inspect_bad_tilts.json` from Inspect Data tab markings. Run after visual inspection.

**Import TomoScout Bad Tilts** (Import category) — imports bad tilt JSON from TomoScout into the project. Replace or Merge mode.

> **Safety:** backup_name must be a new directory that does not exist yet — acts as a write-once lock.

## Inspect Data Tab — Bad Tilt Workflow

The Inspect Data tab has two sub-tabs:

**Tilt Stacks** — visual inspection of tilt series after `ts_import`:

- Folder: `warp_tiltseries/` (auto-filled)
- Navigate: ← → arrow keys or click filename list
- Mark bad: press **B** to toggle current slice as bad; use range input to mark multiple at once
- Save: automatic on every mark → written to `project_dir/inspect_bad_tilts.json`
- Apply to XMLs: Job Builder → **Remove Bad Tilts (Inspect)** → reads `inspect_bad_tilts.json`, sets `UseTilt=False` in WarpTools XMLs

Performance on large datasets: the viewer uses `mrcfile.mmap()` (no full file load), 1536px JPEG downscaling, browser-side caching, and prefetches ±3 neighbouring slices — navigation stays fast even over the network.

**Tomograms** — tomogram viewing and Miss Alignment exclusion management:

- Set folder: `warp_tiltseries/reconstruction/` (auto-filled)
- **Generate preview GIF** — cached per tomogram for fast re-viewing
- **Open in BatchTomoViewer** — external PyQt6 viewer (path set in Software Setup)
- **Open in Tomo Viewer** — trame-based browser viewer, opens in a new tab on port 8788. Requires `pip install cryostarbase[trame]`. For remote access add a second SSH tunnel: `-L 8788:localhost:8788`
- Select which tomograms to include/exclude from Miss Alignment training → `inspect_selections.json`

**Bad tilts from TomoScout:** Job Builder → Import → **Import TomoScout Bad Tilts** → imports a TomoScout `inspect_bad_tilts.json` into your project. Replace mode: overwrites existing. Merge mode: union with existing manual markings.

**Workflow tip:** run `warp_remove_skipped` first (automatic bad tilt removal from taSolution.log), then Inspect Data to catch anything eTomo missed, then **Remove Bad Tilts (Inspect)** to apply to XMLs.
