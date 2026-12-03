# CEED 2027 prep app: working notes (survive compaction)

## User asks (29 Nov 2026)
1. Fix these limits:
   - add hand-sketched or pencil-style figures;
   - add photoreal product photos (use HDRI Cycles renders);
   - improve phone zoom with pinch and pan, and bigger figures.
2. Deep research on Part B drawing questions, and add Part B to the mock, so it becomes a proper full mock.
3. Deep predictive analysis for Part A and Part B for 2027. Build the papers as close to the prediction as possible.
4. Run PYQ mocks for the past 5 years (2022–2026) on key dates.
5. Daily system: a full predicted mock of both Part A and Part B **every day** (the user chose this), plus a countdown to the exam.
6. Time each question with a target time, so the user doesn't over-solve. Add a pacing table to the playbook.
7. Be transparent about the limits that remain.

## Research
- Background subagents are writing to /home/claude/research_notes/CEED 2027 Part B and prediction/:
  - keys_2022..2026.json
  - ceed2027_facts.json
  - partB_structure_and_questions.md
  - partB_scoring_advice.md
  - partA_trends_prediction.md
- After they finish, spawn the report writer → /home/claude/reports/CEED 2027 Part B and prediction.md → SendUserFile.
- Category data per question for 2017–2026 is in /home/claude/analysis/data.py.

## Predicted Part A blueprint (44 Q), weighted to 2024–2026
MECH 6, SPO 5, VIEW 4, LOGIC 3, ROT 3, FOLD 3, COUNT 2, CUBE 2, DATA 2, NUM 1, OBS 2, TYPO 2, COL 1, ERGO 2, MAT 2, ANIM 1, GK (ART/DES/CRAFT/ENV) 2, LANG 1

## Infrastructure
- bpy python: /home/claude/bvenv/bin/python
- Old generators: /home/claude/p2/gen_*.py
  - p3/pool_old.py runs them seeded: `python pool_old.py ROOT TID:SEED ...` → ROOT/TID/SEED/TID.json + images.
  - Seeding works by patching np.random.default_rng.
- Artifact capabilities to use:
  - db: per-user progress, synced across devices; declare {db:{},user:{}}, path data/users/<id>/...;
  - sample: {images:true}, for AI feedback on photos of Part B sketches.
  - Both resolve to null on Netlify → fall back to localStorage.
- Previous artifacts:
  - Paper 1: slug 1e66c836-ce1e-4326-9ac6-5e6007b68040
  - Paper 2: slug 25bd2111-08e0-4075-897b-414dbad77125, https://claude.ai/artifact/5fHjSPCfntHj1yJ8Tevdm6
- Doc: container 53b88fec-1410-49b4-b37f-99d2c4555e4c; playbook body node 46573bbd-d460. The Paper 2 line is block mw0kbvphpwe.30410 (rev 19).

## Status log
- Task ids: 9 research, 10 figure fixes, 11 generators, 12 Part B, 13 app, 14 doc, 15 check and publish.
- CEED 2027 is on Sun 17 Jan 2027, 09:00 IST (countdown to 2027-01-17T09:00:00+05:30), from the official brochure.
  - Part A: 09:00–10:00. Part B: 10:00–12:00.
  - Part B has 5 questions, all compulsory, 20 marks each: Sketching, Creativity, Form Sensitivity, Visual Sensitivity, Problem Identification. Answers go in a paper booklet; no watercolours.
  - Final score = 0.25A + 0.75B. Draft keys come out on 19 Jan.
- Keys for 2025 and 2026 are in the research_notes JSON. 2025 Q41 was dropped (+3 to all). 2026 NAT answers are ranges (min/max).
- Paper and key PDFs: https://www.ceed.iitb.ac.in/2027/downloads/CEED_20XX_Question_Paper.pdf and CEED_20XX_Answer_Key.pdf
- Research is done (5 sets of notes). The report writer is running in the background → /home/claude/reports/CEED 2027 Part B and prediction.md (send it with SendUserFile).
- Background agents are writing banks: banks/gk.json (120 GK), banks/lang.json (50), banks/tech.json (MAT 85, ERGO 85, ANIM 40).
- 2022 and 2023 papers have 41 Q and 100 marks (NAT +3, MSQ +3 with −0.2 or −0.25 if not fully correct, MCQ +2 / −0.5). The 2024 key has OR alternatives, and 2024 Q14 was dropped (+4 to all). The JSON keys have accepted[] lists.
- Part B 2020–2026: Q1 Sketching (pencil only, often from a point of view or as 4-frame action), Q2 Creativity (4-frame titled story from symbols), Q3 Visual Sensitivity (a set of 4 consistent black icons, or font extrapolation), Q4 Form Sensitivity (derive a product from a given form), Q5 Problem Identification (problems; 2026 added "How can we" + 2 solutions).
- Revised 2027 blueprint (from research):
  - Spatial 18: VIEW 4, ROT 3, FOLD 3, COUNT 3, CUBE 2, SPO 3
  - Observation 9: OBS 2, COL 1, TYPO 2, ERGO/UI 2, ANIM 1, plus gestalt/percept 1
  - MECH 5; DATA/LOGIC/quant 4; patterns 3; MAT 3; GK 2 (LANG on alternate days)
  - NAT: 4–5 counting and 3–4 calculation.
- Generators written and tested:
  - g_logic: NUM_fig, LOGIC_odd, ROT_figrot, ARR_row, SPO_jigsaw, COUNT_squares, OBS_embedded
  - g_mech: MECH_gears, MECH_lever, MECH_pulley
  - g_vis: written but not yet tested
- Old generators that really vary with the seed: A1 A3 A4 A5 A6 B1 B2 B6 B9 C13. The rest are fixed and can be used at most once. A9 needs Polygon patched into gen_d.
- 29 Nov, later. The renders now run as background processes:
  - pool_old.py jobs (jobs_n.txt / jobs_s.txt) → p3/pool/<TID>/<seed>/, logs pool_n.log and pool_s.log. Seeds 501+ are in SKETCH style.
  - forms.py queues after the pool → p3/forms/form_###.png (56 forms for Part B Q4).
  - The shared /tmp files in p2 generators are fixed with POOL_TMP. Never run two processes without distinct POOL_TMP.
- Part B generator: p3/partb.py, make_set(rng, out, form_png) → 5 questions (icons come from lucide-static, ISC licence, in p3/icons).
- New generators are all tested: g_logic, g_mech, g_vis, g_data. Runner: pool_new.py ROOT TID:a-b (PYTHONHASHSEED=0).
- Templates still to do: VIEW_side (Blender), FOLD_unfold MCQ, MECH speed MCQ and lever-tip MCQ (optional), product photo renders for MAT.
- The research report has been delivered (SendUserFile) and the user has a progress message. Task 9 is done.
- 13:55. My own banks are written and validated: bank_gk.py (GK 97 + LANG 25) and bank_tech.py (MAT 54, ERGO 38, ANIM 28). The bank subagents hit the rate limit, so they are not used.
- The pools are complete: pool/ (old seeded, plus E1 side view and extra C13), pnew/ (56 instances of each 2D template), forms/ (56), photo/ (photoreal MAT, rendering in the background, about 1.3 min each).
- app/index.html is written: home countdown, calendar, day view, Part A exam/learn with per-question target bars, results with pacing and topic analysis, Part B with timer + rubric + photo + AI feedback (sample), past-paper answer sheet, progress, pacing guide, about/limits.
- assemble.py → app/data (48 days, about 700 KB each, 34 MB). Run it with system python3, not bvenv.
- test_app.py passes: 150/150 for the day paper, 150/150 for PYQ 2024, the lightbox works, no JS errors.
- Doc playbook: the pacing table and the daily system section are inserted after block mw0kbvphpwe.30410 (rev 20). The app link still has to be added after publishing.
- Still to do: final assemble with photos → test → publish_files (index.html + data/**) → declare_capabilities {db:{}, user:{}, sample:{images:true}} → Netlify zip → add the link to the doc → final message.
- 14:10. Done: the app is published (slug 9e812f6c-d779-450a-a77d-7e81a1c32f33, https://claude.ai/artifact/LaDzWTDCvQLjUb47LTKaFL, capabilities db/user/sample declared). The Netlify zip is sent. The doc link is added (block mw0kbvphpwe.33260, rev 21).
- 30 Nov, round 2: the user asked to fix the remaining limits. Done or in progress:
  - The past-paper keys got a 3rd independent read, with 0 mismatches over all 5 years.
  - The 2022 MSQ penalty of −0.2 is confirmed by the CEED 2022 brochure copy (pahaldesigns.com hosts the official PDF).
  - New generators: ARR_circle (MCQ) and FOLD_unfold (MCQ). FOLD_punch now uses 3 folds more often.
  - Blueprint: ROT_figrot and ROT_mirror_text alternate, and the freed slot alternates FOLD_unfold and ARR_circle. Bank slot 26 rotates ANIM / SCI / ERGO.
  - The app has Part B band descriptors (also fed into the AI prompt) and progress backup/restore.
  - photo.py adds matka, bucket and PET; 40 photos are re-rendering into p3/photo.
  - The bank agents (a37be270…, a6e946cb…) were resumed and write banks/gk.json, lang.json and tech.json (with SCI). assemble.py merges these if present.
- Reachability: only GitHub and the package registries are reachable. HF, Wikimedia, Netlify API and ceed.iitb.ac.in are all blocked, so real photos and a Netlify deploy are not possible from here.
- 30 Nov 00:50. Round 2 published (version 1795979561-0e3c):
  - banks merged: 441 bank items used, max 2 repeats; 27 photos; SCI added.
  - All tests pass. The new zip is sent.
  - Still remaining: real photos (network), the inherent uncertainty of the prediction, real Part B evaluators, the manual Netlify upload.

## 3 Dec 2026: quality pass (Claude Code, Windows)
- User: "questions feel subpar compared to CEED", so all 48 Part A papers were rebuilt.
- New files:
  - g_ceed.py: 16 CEED-modelled generators; see its docstring for the CEED question numbers.
  - bank_ceed.py: 76 applied items, including 8 calculation NATs.
  - assemble_util.py: uri() and conv_new().
  - assemble2.py: the new blueprint, bank interleaving 2 new to 1 old, and the DROP index sets.
- Pools are in pnew2/ (pool2.log). Run `PYTHONHASHSEED=0 python pool_new.py pnew2 TID:a-b`; pool_new.MODS includes g_ceed.
- Fonts: Windows fonts plus p2/fonts. LibreBaskerville.ttf is a 14-byte stub, so it isn't used.
- Dropped types: ARR_row, ARR_circle, CLOCK_angle, LOGIC_matrix, NUM_fig, MECH_lever, MECH_tip, MECH_pulley, COL_contrast, TYPO_anatomy, DATA_nat, ANIM_frames. The GEN and LANG banks are dropped too.
- Results:
  - 150/150 on all 48 days;
  - 352 bank items used, max reuse 3;
  - old data backed up in ../../06_Backups/;
  - deployed with the Netlify CLI.
