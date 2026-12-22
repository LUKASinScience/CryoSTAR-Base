# Lab notebook and pitfalls

## Lab Notebook (notes.md)

Every project has a `notes.md` that serves as a living lab notebook.

**Auto-documented:** when you save Setup tabs, key parameters (voltage, pixel size, particle diameter, collection date, investigator) are appended to notes.md.

**Manual notes:** click the **Notebook** tab to edit directly in the browser. Supports full Markdown.

**Export:** Export as `.md` or PDF. The `.md` file can be opened in any text editor or rendered on GitHub.

**Notion sync:** if configured, notes sync to a Notion page (requires Notion API token in Software Setup).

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

## Tips & Common Pitfalls

**pixel_size vs raw_pixel_size**  
`raw_pixel_size` = detector pixel size (e.g. 1.071 Å). `bin_pixel_size` = after binning (e.g. 10.71 Å). RELION calculators use raw; all WarpTools/PyTom jobs use binned. They are separate — entering the wrong one silently breaks downstream resolution estimates.

**tomo_suffix**  
Automatically derived as `_` + `bin_pixel_size` to 2 decimal places + `Apx`. E.g. `bin_pixel_size = 10.712` → `tomo_suffix = _10.71Apx`. The 2dp rounding matches the WarpTools MRC header exactly, preventing voxel-size mismatch warnings in PyTom.

**MDOC pretilt for FIB-lamella**  
FIB-lamella datasets have a physical stage pretilt (typically ±9°). Use either:

- Pretilt Correction Tab → Pretilt Correction → corrects MDOCs before ts_import
- Or: `ts_import --tilt_offset {pretilt_angle}` directly in the job

Both approaches result in the same corrected tilt angles in WarpTools.

**ts_import_alignments folder structure**  
`ts_import_alignments` expects **one sub-folder per tilt series** (e.g. `import_alignments/TS_NAME/TS_NAME.xf`), not a flat folder. `ts_etomo_patches` already writes into this structure directly (`warp_tiltseries/tiltstack/TS_NAME/`) — point `--alignments` there. For AreTomo3-derived alignments, `get_aretomo3_alignments.py` builds the same structure. Do not manually copy .xf files into a flat directory.

**warp_remove_skipped backup**  
The backup folder must not already exist — this prevents accidental double-runs from overwriting your XML backup. Use a date-stamped name like `xml_backup_20260622_all_tilts`.

**Miss Alignment + remove_skipped order**  
Miss Alignment needs all tilts active. Run Miss Alignment first, then remove_skipped. Or: reactivate all tilts → Miss Alignment → remove_skipped → re-reconstruct.
