# CEED 2027 prep: handover from the Claude chat (29 Nov – 2 Dec 2026)

Everything built in the chat is in this folder. Read this file first. It explains what each part is, where the live versions are, and how to carry on, whether in a new chat, Claude Code or by hand.

---

## 1. Live links (claude.ai, private to you until you share them)

| What | Link |
|---|---|
| **CEED 2027 Daily Mock app**: countdown, a full predicted mock every day, past-paper Sundays, progress | https://claude.ai/artifact/LaDzWTDCvQLjUb47LTKaFL |
| **Strategy doc** with 3 tabs: deep research on Part A, the 10-year question analysis, and the learn & practice playbook (modules M1–M12, pacing table, daily system) | https://claude.ai/artifact/BLcmer36FciT3ojLmszEmy |
| Practice Paper 1 (44 Q) | https://claude.ai/artifact/4kjp7TpndTnXixXPNM95jD |
| Practice Paper 2 (44 Q with rendered exam-style figures) | https://claude.ai/artifact/5fHjSPCfntHj1yJ8Tevdm6 |

The strategy doc isn't copied here as a file. Open the link and use its download/export menu (Word, PDF or Markdown) to keep an offline copy.

---

## 2. What's in this folder

| Folder | Contents |
|---|---|
| `01_App site (deploy this folder)` | The complete Daily Mock app: `index.html` + `data/manifest.json` + `data/days/*.json`, one full Part A + Part B mock per day from 30 Nov 2026 to 16 Jan 2027. It is a static site that runs on any web host. |
| `02_Netlify zip` | The same site zipped, for drag-and-drop on https://app.netlify.com/drop |
| `03_Research` | The full research report (`CEED 2027 Part B and prediction.md`), the raw research notes, and the official answer keys 2022–2026 as JSON |
| `04_Practice papers 1 and 2` | Paper 1 and Paper 2 as standalone HTML files (open in any browser) |
| `05_Source code` | Everything used to generate the questions, figures and app, so the papers can be rebuilt or extended (see section 7) |

---

## 3. Exam facts (official CEED 2027 brochure)

- **Date:** Sun 17 Jan 2027. Part A 9:00–10:00 (computer-based), Part B 10:00–12:00 (on paper).
- **Part A:** 44 questions, 150 marks.

  | Section | Questions | Marks | Negative |
  |---|---|---|---|
  | NAT | Q1–8 | +4 | none |
  | MSQ | Q9–18 | +4 | −1 if any wrong option is ticked |
  | MCQ | Q19–44 | +3 | −0.5 |

  MSQ partial marks: ticking some correct options and no wrong ones gives 1 mark per tick.
- **Part B:** 5 compulsory questions × 20 = 100 marks. Q1 Sketching, Q2 Creativity, Q3 Visual Sensitivity, Q4 Form Sensitivity, Q5 Problem Identification. Water colours are not allowed.
- **Final score:** 0.25 × Part A + 0.75 × Part B. Part B is evaluated only if you clear the Part A cut-off (General: mean + ½ SD; recent values 50.3 in 2024, ≈54 in 2025, 47.8 in 2026, out of 150).
- **Key dates:**
  - admit card from 1 Jan 2027, 1 PM
  - draft key 19 Jan
  - final key 26 Jan
  - cut-off 4 Feb
  - results 3 Mar 2027

## 4. Predicted 2027 blueprint (estimate from 2020–2026 trends)

- **Part A:**
  - about 18 visual-spatial (views, rotation, folding, counting, cubes, other spatial)
  - 8–9 observation and design sensitivity (colour, typography, UI and ergonomics, animation and film)
  - about 5 mechanisms
  - about 4 analytical / data
  - about 3 patterns
  - about 3 materials and manufacturing
  - 1–2 art and culture
  - 0–1 language
  - NAT is mostly counting (4–5) plus calculation (3–4).
- **Part B styles:**
  - Q1: a scene from an unusual point of view, or a 4-frame action sequence (pencil only)
  - Q2: a 4-frame titled story from given symbols
  - Q3: a set of 4 consistent black icons (sometimes a font or logo)
  - Q4: derive a product from a given abstract form
  - Q5: identify problems, or the 2026 format of "How can we…" statements plus 2 sketched solutions

## 5. Your daily system (the app runs it)

- **Every day:** a full predicted mock. Part A in exam mode (60 min), then Part B (120 min, drawn on paper and self-marked against the printed criteria; AI feedback on a photo works inside Claude).
- **Past-paper Sundays:** 6 Dec (2022), 13 Dec (2023), 20 Dec (2024), 27 Dec (2025), 3 Jan (2026). Open the official PDF next to the app's answer sheet; it scores with that year's key and marking scheme.
- **Grand mock:** Sun 10 Jan, starting at 9:00 like the real day.
- **After each paper:** read Results, redo the two slowest questions untimed, and revise the weakest topic using the playbook module.
- **Pacing:** each question has a target time. Move on at 1.5× the target and come back later. The full table is in the app (Pacing guide) and in the playbook.
- **On a heavy day:** do Part A plus one Part B question rather than skipping.

## 6. Hosting the app on your own URL

The app is a plain static site, so any of these works:

- **Netlify Drop (1 minute):** sign in at https://app.netlify.com/drop and drag `02_Netlify zip/ceed2027-daily-mock-netlify.zip` (or the `01_App site` folder) onto the page. A drag-and-drop upload doesn't run the PIN-gate edge function, so the site would be open to anyone. Use the CLI (section 10) to keep the PIN.
- **Vercel CLI:** open a terminal in `01_App site (deploy this folder)`, then run `npx vercel` and, for production, `npx vercel --prod`. It asks you to log in the first time.
- **Netlify CLI:** in the same folder, run `npx netlify-cli deploy --dir . --prod`.
- **GitHub Pages:** push the folder to a repo, then go to Settings → Pages → Deploy from branch.

Note: progress sync across devices and Part B AI feedback only work inside Claude. On Netlify or Vercel, progress is saved in that browser; use **Back up progress / Restore** on the home screen to move it between devices.

---

## 7. How the papers were made (for rebuilding or extending)

- **Spatial and mechanism figures** are rendered from real 3D models in **Blender 4.2 (bpy, headless)**: line-art via Freestyle, flat technical shading, a pencil-sketch mode, and photo-realistic Cycles renders for products. Every answer is computed from the model. Examples:
  - visibility is proved with colour-ID renders;
  - cube nets are folded in simulation;
  - gear directions and speeds are propagated through the train;
  - fold-and-punch holes are unfolded geometrically;
  - triangle and square counts are brute-forced;
  - seating puzzles are solved by enumeration, so each has exactly one solution.
- **2D generators** (logic, patterns, colour, typography, data charts, locus, jigsaw, embedded figures, clocks) use matplotlib and Pillow with the same compute-and-check approach.
- **Fact questions** (GK, crafts, design history, materials, ergonomics/UX, film, science reasoning, language) come from a bank of about 650 questions, fact-checked against sources by hand and by research helpers. The `src` field in `banks/*.json` lists the source.
- **Part B prompts** are composed from curated lists in the 2020–2026 format, with official-style criteria and 5/3/1 band descriptors. Q4 forms are Blender renders; Q2 symbols are Lucide icons (ISC licence).

`05_Source code` layout:
- `p2/`: the Blender generators from Paper 2.
  - Helpers: `rlib.py` (render), `vox.py` (voxels), `netsim.py` (cube nets), `common.py`.
  - Generators: `gen_a.py`–`gen_e.py`, plus `build2.py` / `app2.html` (Paper 2 engine) and `fonts/`.
- `p3/`: the daily-mock system.
  - 2D generators: `g_common.py`, `g_logic.py`, `g_mech.py`, `g_vis.py`, `g_data.py`.
  - Seeded runners for the Blender and 2D generators: `pool_old.py`, `pool_new.py`.
  - Renders: `forms.py` (Part B forms), `photo.py` (product photos).
  - Content: `partb.py` (Part B generator), `bank_gk.py`, `bank_tech.py`, `banks/*.json`.
  - `assemble.py` builds `app/data`.
  - `index.html` is the app; tests: `test_app.py`, `test_pyq.py` (Playwright).
  - `NOTES.md` is the build log.
- `paper1/`: Paper 1 source (`questions.js`, `app.html`).
- `analysis/data.py`: the category of every question in 2017–2026, used for the blueprint.

Rebuild needs Python 3.11 with `bpy==4.2`, numpy, trimesh, shapely, matplotlib, Pillow, cairosvg and scipy. The paths in the scripts point to `/home/claude/...` (the chat's workspace), so change them to your folders. Typical flow:
1. Run the generators to fill pools with seeded questions, e.g. `python pool_old.py POOL A3:1 A3:2 …` and `python pool_new.py PNEW MECH_gears:1-56`.
2. Run `python assemble.py` to build `app/data`.
3. Run `python test_app.py` to test.

---

## 8. Known limits (as of 2 Dec 2026)

- **Product images are photo-realistic renders, not real photographs.** The chat workspace couldn't download images from the web. Real photos you add can be turned into questions.
- **The 2027 blueprint is a prediction;** the real mix can differ.
- **Part B marking** is self-marking plus optional AI feedback, not IIT Bombay's evaluators. Get a few answers checked by a senior or mentor.
- **Answer keys:** the past-paper keys were cross-checked three times against the official PDFs (all agree), but always trust the official PDF if anything looks off.
- **Bank repeats (after the 3 Dec quality pass):** 352 different bank questions fill the knowledge slots across the 48 papers. Some repeat, up to 3 times (28 items), mostly the calculation NATs. See section 11.

---

## 9. Carrying on in a new chat or Claude Code

Paste this to give the next session the context:

> I'm preparing for CEED 2027 (exam 17 Jan 2027). The folder "D:\Anutosh Ceed" has my prep app (static site in "01_App site"), research report and keys ("03_Research"), and the full generator source ("05_Source code", see `p3/NOTES.md` and the handover file). Read "00_READ_ME_FIRST - Handover.md" first, then help me with: …

Things worth doing next:
- deploy the site to Netlify or Vercel;
- add real product or craft photos as questions;
- extend the papers past 16 Jan if the exam date changes;
- get a mentor review of Part B answers.

---

## 10. Set up on this PC (2 Dec 2026, Claude Code)

- Unpacked the three zips: `01_App site (deploy this folder)` (from the Netlify zip; it hadn't transferred as a folder), `03_Research/reports` + `research_notes`, and `05_Source code/{analysis,p2,p3,paper1}`. The zips are kept.
- The app runs locally and was checked: all 48 days load (44 Part A + 5 Part B questions each), figures render, no console errors. To run it: `python -m http.server 8765 -d "01_App site (deploy this folder)"`, then open http://localhost:8765.
- Source paths: every `/home/claude/...` path in the 17 Python scripts now resolves from `CEED_ROOT` (defaults to the `05_Source code` folder; override with the `CEED_ROOT` environment variable). Past-paper keys are read from `03_Research/research_notes/...`; Blender's HDRI folder comes from `bpy.utils.system_resource`. The temp folder defaults to the system temp folder instead of `/tmp`.
- Still not installed on this PC: numpy, matplotlib, Pillow, shapely, trimesh, scipy, cairosvg, `bpy==4.2`, playwright. They're needed only to rebuild or extend the papers, not to use the app.
- **Live site:** https://ceed2027-daily-mock.netlify.app (Netlify project `ceed2027-daily-mock`, deployed 2 Dec 2026). It is public but sits behind a PIN page, run by the edge function `01_App site (deploy this folder)/netlify/edge-functions/pin-gate.ts`. A correct PIN unlocks that browser for 90 days. Netlify's own site password needs a paid plan, which is why it's done this way. To change the PIN, follow the comment at the top of that file and redeploy.
- **Redeploy after changes:** open a terminal in `01_App site (deploy this folder)` and run `npx netlify-cli deploy --prod --dir .`. The CLI is already logged in on this PC.

---

## 11. Question quality pass (3 Dec 2026)

Why: the Part A questions felt well below real CEED standard. The 2024–2026 papers ask applied, multi-step questions; ours had too many quick puzzles and recall items.

**Removed** (question types CEED doesn't set, or sets far easier than we did):
- seating and arrangement puzzles (`ARR_row`, `ARR_circle`);
- clock angles;
- Latin-square matrices;
- number-in-figure puzzles;
- lever balancing and lever-tip;
- pulley;
- colour-contrast pick;
- type-anatomy recall;
- trivial data averages (`DATA_nat`);
- frame-count animation;
- the current-affairs (GEN) and vocabulary (LANG) banks;
- 24 weak trivia items from the old GK and tech banks.

**Added:** 16 generated types in `05_Source code/p3/g_ceed.py`, each copied from a real CEED question. Every key is computed and checked.

| Type | What it asks | Modelled on |
|---|---|---|
| `FONT_same` / `FONT_sameM` | which word is in the same typeface (from look-alike clusters) | 2020 Q36, 2025 Q19, 2026 Q22 |
| `FONT_count` (NAT) | how many characters are in a different typeface | 2021 Q6, 2025 Q1 |
| `MONO_len` (NAT) | length of a line of monospaced text | 2025 Q8 |
| `PAIRS_count` (NAT) | complete left/right pairs among rotated, mirrored soles | 2024 Q5, 2025 Q4 |
| `GRID_warp` | the same pattern on a distorted grid | 2022 Q37, 2026 Q27 |
| `OVERLAY_flip` | transparent sheet turned over and overlaid | 2020 Q9/Q17, 2026 Q21 |
| `GESTALT_order` | identify the order of gestalt principles shown | 2026 Q44 |
| `LADDER_min` (NAT) | fewest throws of a special die on a snakes-and-ladders board | 2026 Q8 |
| `CUBE_cut` (NAT) | volume of the piece cut from a cube by a plane | 2026 Q7 |
| `SERIES_fig` | figure series with three rules changing at once | pattern questions, every year |
| `ORDER_*` / `MATCH_*` | order monuments, art movements or icons in time; match dances or crafts to states | GK questions, every year |

**New bank:** `p3/bank_ceed.py` has 76 hand-written items in the 2024–2026 style:
- applied materials and process questions (draft angles, undercuts, joinery);
- mechanisms;
- ergonomics using percentiles;
- UI and observation;
- 8 calculation NATs (volume, density, scale, pixels, pulleys).

These fill the knowledge slots two-to-one with the better half of the old bank.

**Blueprint per paper (average):**
- Spatial: about 18 (VIEW 3.5, ROT 4, SPO 4, FOLD 2.5, CUBE 2, COUNT 2.5).
- Observation and typography: TYPO 2.8, OBS 3, COL 1.
- Mechanisms: MECH 2.8. Science reasoning: SCI 1.6.
- Materials and ergonomics: MAT 2.5, ERGO 2.5.
- Analytical and patterns: AL 0.8, PAT 1, DATA 1.
- GK: ART, DES, CRAFT and ENV, about 3.4 together.
- NAT: 4–5 counting and 3–4 calculation.

The 3D (Blender) items are reused from the old papers, not re-rendered.

**Checks run:**
- all 48 papers have 44 questions in the order NAT 8, MSQ 10, MCQ 26;
- a full set of correct answers scores 150/150 in the app on every day;
- all 5,592 figures decode;
- no generated question repeats across days;
- MCQ answer positions are balanced;
- the new types were spot-checked visually in the app.

**Files:**
- The old data is kept in `06_Backups/app-data-before-quality-pass-2026-12-03/`.
- Rebuild steps:
  1. Generate the pools: `cd "05_Source code/p3"` then `set PYTHONHASHSEED=0` and `python pool_new.py pnew2 GRID_warp:1-70` (and so on for each type).
  2. Build the papers: `set CEED_SRC=<folder with the current data>`, `set CEED_OUT=<new folder>`, then `python assemble2.py`.
- `assemble2.py` reuses the 3D items and Part B from `CEED_SRC`, so point it at the backup to rebuild from scratch. `assemble_util.py` holds the image and format helpers.
- Deployed to https://ceed2027-daily-mock.netlify.app on 3 Dec 2026 with the PIN gate unchanged. The zip in `02_Netlify zip` was rebuilt and now also contains `netlify.toml` and the edge function.

**Not changed:**
- Part B;
- the past-paper (PYQ) mocks.

The claude.ai copy of the app (https://claude.ai/artifact/LaDzWTDCvQLjUb47LTKaFL) was updated the same day with the same page and data (version 5). Cross-device sync and AI feedback are unchanged.
