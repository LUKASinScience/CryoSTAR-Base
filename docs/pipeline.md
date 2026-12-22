# Queue, template matching, RELION

## Queue System

The **Queue** (toolbar button) is a direct submission queue for running multiple jobs in sequence without manual intervention.

**When to use the Queue:**

- You want to run 3–5 jobs back-to-back overnight
- You need a specific order (e.g. ts_ctf → ts_reconstruct → PyTom TM)
- You want GPU-aware scheduling (queue pauses if GPU is busy)

**Modes:**

- **GPU-aware:** waits for GPU to be free between jobs
- **Sequential:** runs jobs one after another regardless of GPU state

**How it works:** add jobs to the queue from the Job Builder (Queue button instead of Run). The queue runs in the background — you can close the Job Builder panel.

The queue is different from SLURM submission: it runs jobs directly on the workstation using your current session.

## PyTom Template Matching Pipeline

```
PyTom Jobs (category: pytom)
  extract_warp_xml    → _pytom/xml/   (copies WarpTools XMLs)
  slabify_loop        → _pytom/slabified/  (creates tomogram masks)
  create_mask         → _pytom/mask/mask.mrc
  create_template     → _pytom/template/template.mrc
  tm_batch / tm_single → _pytom/results/*_job.json + *_scores.mrc
  extract_batch       → _pytom/results/*_particles.star (per TS)
  merge_stars         → _pytom/results/merged.star
  convert_coords      → _pytom/results/converted.star
                        (converts Å coords → pixels, preserves LCCmax/CutOff/SearchStd)
  pytom2warp_export   → WarpTools ts_export_particles
```

**Score columns preserved:** `_rlnLCCmax`, `_rlnCutOff`, `_rlnSearchStd` are kept through the full pipeline from extract → merge → convert → export.

![CryoSTAR-Base PyTom template matching pipeline](assets/screenshots/pytom.png)

Particles then flow into RELION for subtomogram averaging. RELION runs in its own GUI (`relion --tomo &`) — CryoSTAR-Base builds and runs the individual jobs from the command line, or submits them via SLURM, through the **RELION** workflow pill, which includes pixel-size-aware calculators for T, offset, number of classes (K), and angular sampling order (Crowther criterion):

![CryoSTAR-Base RELION T/K/angular-sampling calculators](assets/screenshots/relion-sta-calculators.png)

General-purpose unit conversion and STAR/MRC validation calculators live separately, under **Guide & Checks** in Software Setup:

![CryoSTAR-Base Guide & Checks calculators](assets/screenshots/relion-calculators.png)

## Miss Alignment

Miss Alignment is a self-supervised deep learning alignment refinement tool. It runs **after** `ts_reconstruct` (needs reconstructed tomograms) and **before** repeating CTF + reconstruction.

```
Correct order:
  ts_import_alignments → ts_defocus_hand → ts_ctf → ts_reconstruct
       ↓
  miss_alignment_train   ← on reconstructed tomograms
       ↓
  ts_defocus_hand → ts_ctf → ts_reconstruct   ← repeat with refined alignment
```

> **Important:** `warp_remove_skipped` breaks Miss Alignment (UseTilt=False conflicts with training). If using Miss Alignment, run it *before* remove_skipped, or reactivate all tilts first (check "Reactivate all tilts" in remove_skipped), run Miss Alignment, then re-run remove_skipped.

Miss Alignment requires: WarpTools XML dir, stack dimensions (auto-filled from project config), volume dimensions, pixel size.
