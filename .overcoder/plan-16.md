Status: approved 2026-12-23 (user: "send q2 on the fix run for this issue once it is planned")

---
## Plan 16 · A GIF that reads as an engine, and no fix rounds on the build
**You'll be able to:** get an isometric, muted-colour GIF with the mechanism cut open in 3D and every part visibly separating in the explode, from a build that passes without the three fix rounds proof run 2 needed.

**Runs:** 1

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | gif-iso-build-fixes | opus/high | ~40 | on send |

#### 1 · gif-iso-build-fixes
**Why Opus:** mate-solving behaviour in assembly.py and a section plane decoupled from the view (COM).
**Builds:**
- GIF rule (SKILL.md Render item, build-spec.md § Render, make_gif.py, lint_spec.py): view isometric by default; colours muted (parts that stay put in realistic metal greys, each moving part one muted accent, no saturated toy hues); `section <front|top|right> <mm> mm`: the cut plane named by role plane, independent of the view, so an isometric view shows a 3D cutaway.
- assembly.py: per part, plane/coincident mates before concentric ones (master rod flipped off its pose).
- A static part mated to ground cannot be dragged by a moving part's mate (cylinders followed the pistons): caught before the build or prevented, the worker picks how.
- solidworks.md: material names that exist in SolidWorks 2020 (AISI 4140 does not; 4340 does).
**Done when:** unit tests for the mate order and the static-part case; a copy of D:\Escritorio\testrun10.0skill rebuilt (PASS) and re-rendered with the RENDER/COLOURS the new rule gives: stills + full GIF, judged by overseer and user; touched tests, then the full suite.

**Defaults:** isometric · section kept, but as a 3D cutaway at the cylinder plane · muted colours · version 0.13.0 · no push.
**Cut by ponytail:** a rule for explode visibility (isometric shows the axial moves; checked in the stills) · section planes at any angle (role planes cover it) · own material lookup code (a list in solidworks.md; the server already names close matches).
**Go:** clears run 1 and its merge into main.
---
