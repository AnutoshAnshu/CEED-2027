# CEED 2027 prep: notes for Claude

This repo is a CEED 2027 (IIT Bombay MDes entrance) preparation project.

- The exam is on Sun 17 Jan 2027, 09:00 IST: Part A 09:00–10:00, Part B 10:00–12:00.
- The main product is a static web app with a full predicted mock paper for each day from 30 Nov 2026 to 16 Jan 2027.
- **Read `00_READ_ME_FIRST - Handover.md` before doing anything.** Sections 10 and 11 describe the current state (setup, deploy, PIN gate, the Dec 2026 question-quality pass).

All paths below are relative to the repo root. The handover was written on a PC where the root was `D:\Anutosh Ceed`.

## Layout
- `01_App site (deploy this folder)/`: the live app.
  - `index.html` is the whole app.
  - `data/manifest.json` and `data/days/YYYY-MM-DD.json` hold the papers: 44 Part A questions (NAT 8, MSQ 10, MCQ 26) and 5 Part B questions per day. Images are WebP data URIs.
  - `netlify.toml` and `netlify/edge-functions/pin-gate.ts` are the Netlify config and the PIN gate.
- `03_Research/`: the research report, per-year notes and the 2022–2026 answer keys. `research_notes/partA_trends_prediction.md` drives the blueprint.
- `04_Practice papers 1 and 2/`: two standalone practice papers.
- `05_Source code/`: the generators.
  - `p3/` holds the daily-mock system. The current build script is `p3/assemble2.py`, and `p3/NOTES.md` is the build log.
  - `p2/` holds the Blender generators.
- `06_Backups/`: the papers as they were before the 3 Dec 2026 quality pass, kept for rollback.
- Not in the repo, because they're zips of folders that are already here: `02_Netlify zip/`, `03_Research/research.zip` and `05_Source code/source.zip`. They aren't needed, since deploys use the CLI.

## Run locally
`python -m http.server 8765 -d "01_App site (deploy this folder)"`, then open http://localhost:8765. `.claude/launch.json` has this as `ceed-app`.

Test that scoring works: open a paper in exam mode and fill in the correct answers. Every paper should total 150/150 (NAT +4; MCQ +3 / −0.5; MSQ partial marks, or −1 if any wrong option is ticked).

## Deploy (Netlify)
- **Site:**
  - name `ceed2027-daily-mock`, siteId `e1208dcb-69b7-4edb-93cb-ee466a1d2e73`;
  - URL https://ceed2027-daily-mock.netlify.app;
  - free plan, so there is no Netlify password protection.
- **On a new PC:**
  1. Run `npx netlify-cli login`. The user approves it in their browser.
  2. Open a terminal in `01_App site (deploy this folder)` and run `npx netlify-cli deploy --prod --dir . --site e1208dcb-69b7-4edb-93cb-ee466a1d2e73`.
- **Always deploy with the CLI.** A drag-and-drop upload skips the edge function, which leaves the site open without its PIN page.
- **PIN gate:** the edge function serves a PIN page and sets a 90-day cookie. Only a SHA-256 hash of the PIN is stored.
  - Never type the PIN into a page yourself, and never write it into the repo.
  - To change it, follow the comment at the top of `pin-gate.ts` and redeploy.
  - To check the gate without the PIN: requests to `/` and `/data/...` should return 401, and `/netlify.toml` should return 404.

## claude.ai copy of the app
https://claude.ai/artifact/LaDzWTDCvQLjUb47LTKaFL

- It has the same `index.html` and `data/**`, and declares the capabilities `db`, `user` and `sample` (cross-device sync and Part B AI feedback).
- Only the claude.ai account that owns it can republish it. Republish with the Artifact tool, sending `index.html` plus every `data/` file, and keep those capabilities.

## Rebuilding papers
- **Python packages:** Python 3.11 with numpy, matplotlib, Pillow, shapely and scipy. `bpy==4.2` (Blender) is needed only for the 3D generators.
- **Paths:** scripts find the source folder through `CEED_ROOT`, which defaults to `05_Source code`.
- **Fonts:** the typography generators in `p3/g_ceed.py` use fonts from `C:/Windows/Fonts` plus `p2/fonts`. On a PC without these fonts, the output will differ.
- **Generated pools:** run from `05_Source code/p3` with `PYTHONHASHSEED=0 python pool_new.py pnew2 TID:1-70`. They are written to `p3/pnew2/` and are committed.
- **Build:** set `CEED_SRC` to a folder holding the current `data`, and `CEED_OUT` to a new folder, then run `python assemble2.py`.
  - It reuses the Blender-rendered items and Part B from `CEED_SRC`.
  - Check the output (150/150 on every day, all images decode), then copy it into the app's `data/` and redeploy.
- **Style bar for new questions:** copy the 2024–2026 CEED papers, as in the table in handover section 11. Ask applied, multi-step questions with keys computed by code; avoid trivia and quick puzzles.
