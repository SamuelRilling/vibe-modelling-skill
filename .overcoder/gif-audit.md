# GIF audit · 2026-12-23 · seat #7

Why the skill's GIF reads worse than the stock run's, and what to cut. Findings only, no plan.
Scope: `make_gif.py` (568 lines on `claude/gif-iso-build-fixes-5b9745`), build-spec.md § Render, SKILL.md Render item, lint RENDER.
Compared with: stock SolidWorks run `D:\Escritorio\testrun0.9 stocksw\scripts\render_frames.py` (101 lines + 123 of poses), and the stock 3D Builds GIF.

## What the user sees
- **0.12 (proof run 2):** front view, flat cut, saturated colours → "a children's toy". The explode hides most parts.
- **0.13 copy:** isometric, muted. There is a jump into the explode. There is no transparency, and the cut doesn't let you see inside.
- **Stock SolidWorks (judged better):**
  - Housings 85 % see-through while the engine runs, then a fade to opaque before the explode.
  - The camera orbits smoothly from the run view to the explode view.
  - SolidWorks' own scene: gradient, floor shadow, edges on opaque frames. Realistic grey/black/red.
- **Stock 3D Builds:** a front section through the whole engine (crankcase too), realistic greys, labels.

## Causes (ranked)
1. **We replace SolidWorks' look with our own, and that look is the toy part.** `stage()` and `light()` (~30 lines, raw OLE Invoke, struct-unpacked light types) remove the scene, background, shadows and edges, and relight. Stock kept SolidWorks' defaults and looked like real CAD.
2. **Hard switches, no transitions.** The section is on for the turn and off at the first explode frame (`render`, line 412). The collapsed frame is a turn pose, so it is cut. Per-frame crop changes the zoom at the same moment. Hence the jump. Stock fades transparency over frames and interpolates the camera.
3. **The look is set by rules rewritten after each judgment.** Colours: translucent (0.8), then saturated (0.10), then muted (0.13). View: isometric, then along the axis, then isometric. The section was added, then reshaped. Each rewrite fixed the last complaint and created the next. The stock agent looked at its own frames and adjusted them. Our renderer is fixed, and the skill forbids wrappers.
4. **The section replaced transparency.** A cut seen at an angle shows little; only a square-on cut through the whole engine reads (3D Builds). Transparency reads in any view (stock SolidWorks).
5. **The frame cache caused the per-frame-crop band-aid.** The stills run and the GIF run capture with different cameras (~100 px shift, 8 % zoom), and the cache mixes them.

## Bloat (ponytail-audit; biggest cut first)
- `delete:` frame cache. `spec_key`, `load_frame`, `save_frame`, the box-in-filename scheme and the missing-frame logic in `main`. The render now takes 6 min, and the cache is the source of the camera mismatch. Replacement: render in one go. ~-40.
- `delete:` the separate `--stills` capture session. Take the stills from the GIF's own frames, which also removes cause 5. ~-15.
- `native:` the TIFF print-capture machinery: `TIFF_PREFS`, DPI/paper prefs saved and restored, `grab`'s edge check, `trim`, `place`, `crop_box`. Replacement: `ViewZoomtofit2` + `SaveAs3` PNG per frame, as stock does (600 px looked fine to the user). Needs one test frame to confirm the anti-aliasing is acceptable at the GIF size. ~-60.
- `native:` `stage()` + `light()`. Replacement: SolidWorks' default scene, lights and shadows, and edges on opaque frames. ~-30.
- `shrink:` `moves` / `outward` / `axis_in_assembly`, a COM lookup of an axis for `outward along …`. The assembly script already computes every pose in `params.py`, so it can write signed direction vectors into EXPLODE. ~-35.
- `shrink:` `driver_dimension` walks the feature tree for the angle mate. Replacement: `assembly.py` names the DRIVER mate when it makes it, and the renderer looks it up by name. ~-15.
- `yagni:` RENDER's seven fields (size, view, section, turn frames, explode frames, hold, ms per frame). The skill proposes all of them every run and the user never sets them, so they spend tokens in every reply and are a surface for rule churn. Replacement: renderer defaults; RENDER keeps the file and, at most, the view. Also smaller lint and build-spec § Render.
- `yagni:` the explode-gap rule added in 0.13 (distance = held part's + depth + 5 mm), tuned to one engine. Replacement: the stock approach, larger outward distances and a camera that fits the exploded state.

Missing, the cheap wins stock had (~+30 lines): a transparency fade on housings during the run, interpolation of transparency and camera between phases, and an orbit to an explode view that shows axial moves.

net: about -195 lines (568 → ~400 with the transitions), 0 deps.

## The branch `claude/gif-iso-build-fixes-5b9745` (not merged)
- **Keep:** `9fda226` (plane mates before axis mates; error for a mated part the DRIVER cannot move) and the material list in `46ff7f0`. These are the build fixes for proof run 2's fix rounds, unit-tested, and the copy rebuilt PASS.
- **GIF, rejected by the user:** `f0dc2eb` (isometric, muted, section by role plane, explode gap rule) and `8703f97` (per-frame crop).
