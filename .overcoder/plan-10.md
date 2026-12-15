Status: built runs 1–2 (pushed 0.7.0) · run 3 pending, the user's · rev 2 · replaces plan-9 (dropped)

---
## Plan 10 · Lean skill, root causes first · rev 2
**You'll be able to:** run the radial prompt with the skill for less than the stock run ($11.60, 29.1 M tokens), compared on time too, and get a mechanism that turns in CAD, no collisions, and a render that survives a SolidWorks crash and shows the mechanism inside. ✎
**Runs:** 2 worker runs (in parallel), then 1 test run by you · **Needs from you:** nothing (Q1–Q2 answered, go given)

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | lean-skill (0.7.0, no CAD) | sonnet/medium | ~30 | on go |
| 2 | render-robust (CAD) | sonnet/medium | ~35 | on go, parallel with 1 |
| 3 | lean-test (your session) | Opus main | — | after 1 and 2 are merged and pushed, and the plugin is updated |

#### 1 · lean-skill
**Builds:**
- Handoff: builders load a fixed `select:` list of the SolidWorks tools they need. A PASS is one line and final; the main session acts only on a FAIL. Tiny parts (≤ ~8 features together) share one builder.
- Assembly: mate only what moves (the driven chain and its pins); static parts are placed fixed at computed transforms. If run 2 finds that fixed parts don't explode, this becomes one lock mate per static part (I forward the result).
- Numeric work goes in a script file that prints results only, never in the reply.
- `geometry.py profile`: bbox and volume of an extruded outline of lines and arcs, including the outer tangent lines of two circles. The spec still writes the points, but the script computes them.
- Look: realistic material colours by default, translucent only where the inside must show; a two-sketch loft is allowed.
- ✎ Render rules: hide parts for the inside view instead of a translucent case; run `make_gif.py --preview` and look before the full render; lint accepts the optional RENDER fields `cutaway` and `orbit`.
- Lint, from plan 8: mid-plane and both-directions extrudes are errors; the circular-pattern and exact-corner rules.

**Done when:** pytest, lint on all build specs and `plugin validate --strict` pass; `geometry.py profile` reproduces the SolidWorks volumes of link-rod v1 and v2 to 0.1 mm³; SKILL.md stays ≤ 318 lines.

#### 2 · render-robust
Touches `make_gif.py`, its test and build-spec.md § Render only, never SKILL.md. ✎
**CHECK FIRST:**
- time one frame of `radial5-engine-v2`, split into rebuild, explode and capture;
- on a two-part test assembly, check that the explode moves a fixed (unmated) component.

**Builds:** each frame is saved as it is made and skipped on a rerun, so a crash resumes instead of losing everything; each distinct pose is rendered once. ✎ Taken from the stock run: `cutaway <instances>` (an extra turn with those parts hidden, so the mechanism shows), `orbit <deg>°` (the camera turns during the explode), `--preview` (3 frames as PNG before the full render); COLOURS default to realistic, not a translucent ground part.
**Done when:** the radial v2 re-render matches the published GIF by eye, a killed render resumes, and the time and the per-frame split are reported. If it still takes over 15 min, stop there: a Python rasterizer would be a plan of its own.

#### 3 · lean-test (you)
Plugin updated to 0.7.0, the same prompt, a new empty folder outside the repo, and "Send" after the first reply. Afterwards I run `stats.py` and add a column to `control-comparison.md`.
**Pass:**
- ≤ 29 M tokens and ≤ $11.60;
- ✎ time is reported against the stock run, not gated;
- every EXPECT passes, the crank turns in SolidWorks, no interference at 4 angles.

**If it misses on tokens:** stop and find out where. No Sonnet or Haiku runs until a lean Opus run passes.

**Answered:** Q1 no time gate, comparison only · Q2 push after runs 1 and 2 are merged

**Defaults:**
- Static parts → fixed transforms, not sub-assemblies (W3).
- `linkage.py` (W5) → not built: it fits only piston engines. The 0.6.4 rule (checks on the written shapes) plus the 4-angle CAD check caught the one clash.
- Python rasterizer (W4) → waits until run 2 measures the render.
- Stock Sonnet baseline, Sonnet main, Haiku builders (W8, W9) → only after run 3 passes.

**Cut by ponytail:**
- A plugin builder agent and a three-way token count. The `select:` list already worked for one builder.
- Building the chain first, with an 8-angle check before the static parts. The chain would be mated twice, and the existing checks caught the one clash.
- `linkage.py`, the rasterizer and the Sonnet/Haiku runs: see Defaults.
- Runs 1 and 2 made parallel: their files don't overlap.
- ✎ A section cut with caps (the stock run's): hiding parts shows the same mechanism, stays true to the CAD, and needs no new geometry.

**Go:** given 2026-12-15 for runs 1–2, their merges, and the push after both. Run 3 is yours.

ctx 43%
---
