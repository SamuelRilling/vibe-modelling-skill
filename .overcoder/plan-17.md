Status: proposed (written by seat #7 at the user's request, 2026-12-23; seat #8 presents it and needs the user's go)

---
## Plan 17 · A GIF that looks like the stock SolidWorks one, at least, from a renderer a third smaller
**You'll be able to:** get a GIF that reads as a real engine.
- **Look:** SolidWorks' own scene and shading, realistic colours, isometric view.
- **Running:** the housings are see-through, so the pistons and rods are visible moving inside.
- **Into the explode:** the housings fade to solid and the parts move apart smoothly, every part visible, with no jump.

The build also stops needing the three fix rounds that proof run 2 needed.

**Runs:** 1 (+ one merge step by the overseer before it) · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 0 | build fixes onto main | overseer | — | on go |
| 1 | gif-stock-look | opus/high | ~45 | after step 0, SolidWorks open |

#### 0 · build fixes onto main (overseer, no session)
Cherry-pick from `claude/gif-iso-build-fixes-5b9745`:
- `9fda226` (plane mates before axis mates; error for a mated part the DRIVER cannot move);
- the `solidworks.md` material list from `46ff7f0`, without its 0.13.0 bump (run 1 makes 0.13.0).

Run the touched tests (`uv run --with pytest pytest tests/test_mates.py tests/test_assembly.py`), then commit on main. The branch's two GIF commits are dropped.

#### 1 · gif-stock-look
**Why Opus:** it rewrites the COM renderer and judges the look against a reference. A run that only follows rules has failed twice.
**Why ~45 turns:** a renderer rewrite, one self-review round on the look, and one full render.

**Reference:** the stock SolidWorks run's renderer, `D:\Escritorio\testrun0.9 stocksw\scripts\` (`render_frames.py`, `sw_link.py` (`view_from`, `set_color`), `make_gif.py`, `anim_timing.py`; 250 lines in all), and its GIF `radial_engine.gif`, which the user judged better. Read them; copy nothing into that folder.

**CHECK FIRST** (on a copy of `D:\Escritorio\testrun10.0skill` in the scratchpad; never write in `D:\Escritorio\testrun*`; move the copy's SLDPRT/SLDASM away and rebuild them with `build.py` if the merged build fixes need it):
1. A frame saved with `SaveAs3` to PNG after `ViewZoomtofit2`, then resized to the GIF width, is smooth enough next to the 0.12 TIFF print capture. If yes, the TIFF machinery goes; if not, it stays and only the frame cache and the stills session go.
2. SolidWorks' default scene and lights, untouched (no `stage()`/`light()`), give a frame that is not dark in isometric.

**Builds:**
- `scripts/make_gif.py`, rewritten to follow the stock run's approach. One render session makes every frame:
  - **Look:** SolidWorks' document scene, lights and shadows kept. Shaded with edges on opaque frames, shaded without edges while the housings are see-through (the stock run's rule: the edges of see-through fins hide the pistons). The view is isometric.
  - **Sequence:**
    - Turn with the housings see-through, at their COLOURS `transparent` value.
    - Fade them to opaque over a few frames.
    - Explode all steps in order, each step's motion eased (smoothstep), with zoom-to-fit on every explode frame so the frame widens continuously.
    - Hold, collapse in reverse, fade back to see-through, loop.
    - No section, and no switch between two frames that differ in more than one eased value.
  - **Camera move (optional):** an orbit during the explode from the run view to a view that shows parts moving along the turn axis. Only if the isometric explode hides parts; otherwise it is left out.
  - **Deleted:** the frame cache (`spec_key`, `load_frame`, `save_frame`, box-in-filename, the missing-frame logic), the separate `--stills` capture session (stills are picked from the GIF's own frames), `stage()`/`light()`, the per-frame crop, `show_section`. Delete the TIFF machinery (`TIFF_PREFS`, `grab`, `trim`, `place`, `crop_box`) if CHECK FIRST 1 passes.
  - **Kept:** `instances`, `add_explode_view`/`show_exploded`, `driver_dimension`, `outward along …` directions, `check_explode`.
- **RENDER line:** `RENDER: <file>.gif [· view <isometric | front | top | right>]`.
  - The renderer owns size (800 px wide), frames, hold and timing as constants.
  - `lint_spec.py` accepts and ignores the old fields (`px`, `turn`, `explode`, `hold`, `ms`), so existing specs and the user's proof folders still render. It drops the `section` field.
  - Update `build-spec.md` § Render and `tests/test_lint_spec.py`.
- **COLOURS rule** (`SKILL.md` Render item, `build-spec.md` § Render):
  - Realistic material colours: cast aluminium, steel, dark crankcase, brass or bronze where real. The moving parts get at most one accent: the driver part, in a deep colour as in the stock run.
  - The housings that hide the mechanism (crankcase, cylinders, heads) get `transparent 0.8–0.9`, which applies only while the engine turns.
  - Remove the saturated-hue and section sentences. The explode rule on main stays ("none ends in front of or inside another").
- **Self-review, once:** put three frames each of the run, the fade and the explode, from both the new GIF and the stock SolidWorks GIF, side by side in one PNG. Judge them against the user's criteria, in their words:
  - "not a children's toy";
  - isometric;
  - the explode shows every part;
  - no jump into the explode;
  - you can see inside the engine.
  Change what fails, once, through the renderer's constants or the COLOURS rule, never through a value tuned to this engine. Give the comparison PNG's path in the report.
- `plugin.json` → 0.13.0.

**Done when:**
- The copy renders the full GIF in one command, and the report gives the render time (0.12 took 6 min; stock about 4). Paths of the GIF, the stills and the comparison PNG are in the report.
- The overseer reads the comparison PNG against the five criteria, then the user judges the GIF.
- `make_gif.py` is at least 150 lines shorter (568 → about 400 or less).
- Touched tests (`tests/test_make_gif.py`, `tests/test_lint_spec.py`) pass, then the full suite once (`uv run --with pytest pytest`).

**NOT YOURS — stop and report:** a change to the build, the mates or the part geometry; a new spec field; a value tuned to the radial engine; a push.

**Defaults** (doing these unless you say otherwise):
- See-through housings during the turn, not a cut. Stock SolidWorks shows the inside from any view, and the angled cut in 0.13 didn't.
- The section field is deleted.
- The renderer picks the size and timing; the RENDER line keeps the file name and the view.
- The cherry-pick drops the 0.13.0 bump; this run makes 0.13.0.
- Push → ask after you judge the GIF.

**Cut by ponytail:**
- Writing explode directions as signed vectors instead of the COM axis lookup: a format change across the skill, spec, lint and assembly script for about 35 lines, and not what you see.
- Naming the DRIVER mate in assembly.py so the renderer can skip the feature-tree walk: works today, and it touches the build.
- Labels on frames (3D Builds had them): nobody asked for them.
- A second self-review round: the user judges after one.
- The frame cache: its resume-after-crash case is cheaper as a rerun now that a render takes minutes.
- The explode-gap rule from the rejected branch: tuned to one engine.

**Go:** clears step 0, run 1 and its merge into main. Not a push.

ctx 70%
---
