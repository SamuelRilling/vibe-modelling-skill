Status: proposed (rev 2, seat #8, 2026-12-23: seat #7's plan checked against the code and the GIFs, then reworked)

---
## Plan 17 · A GIF at least as good as the stock SolidWorks one (rev 2)
**You'll be able to:** send a design and get, from the one build command, a GIF with SolidWorks' own look. The engine runs inside see-through housings, the housings turn solid, the camera swings round, and every part comes out where you can see it. The build also stops needing proof run 2's three repair rounds.
**Runs:** 1, plus one merge step by me · **Needs from you:** Q1 and a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 0 | build fixes onto main | overseer | — | on go |
| 1 | gif-stock-look | opus/high | ~45 | after 0, SolidWorks open, after tonight's usage reset |

#### 0 · build fixes onto main
**Builds:** cherry-pick `9fda226` and the material list of `46ff7f0`, without its version bump. The two rejected GIF commits stay out.
**Done when:** `uv run --with pytest --with pywin32 --with pillow pytest tests/test_mates.py tests/test_assembly.py` passes with none skipped.

#### 1 · gif-stock-look
**Why opus/high:** it rewrites the SolidWorks renderer and judges a picture against a reference. **Why ~45 turns:** rewrite, two test models, one look correction.

**Q1** Which camera while the engine runs? *I'd pick the stock run's: from the front, turned and raised, swinging to true isometric for the explode. The stock GIF you preferred isn't isometric while it runs, and a true isometric squashes the star. The other option is isometric throughout; it differs by one word in the RENDER line. A plain "go" takes my pick.*

**Builds**
- `scripts/make_gif.py`: one session, no cache, about 90 captures.
  - Look: the document's own scene, lights and shadows. Planes, axes, origins and sketches hidden. Edges on when the housings are solid, off while they are see-through.
  - Frame: a square document window (`IModelView` FrameState/FrameWidth/FrameHeight), then zoom to fit, `SaveAs3` PNG, scaled to 600 × 600. One palette per frame, as stock does, so the background gradient doesn't band.
  - Camera: `view front`, `right` or `top` = that side, turned and raised (front = from (0.45, 0.35, 1.0)), moving smoothly to isometric over the whole explode. `view isometric` = no move.
  - Sequence: turn 36 frames → housings fade to solid 5 → explode 48 in total, shared between the steps, zoom to fit on each → hold 1 s → the same frames backwards, every second one of the explode → fade back → loop. No DRIVER: no turn and no fade.
  - Stills sheet (start, quarter turn, fully exploded) cut from the GIF's own frames.
  - Deleted: frame cache, `--stills`, TIFF capture, `trim`/`place`/`crop_box`, `stage`, `light`, section. Kept: the helpers `assembly.py` and `build.py` import, the explode view and `check_explode`.
- `scripts/build.py`: a passing assembly with RENDER ends with the full GIF and the stills sheet, instead of stills and a second command.
- `scripts/lint_spec.py`: `RENDER: <file>.gif · view <front | right | top | isometric> [· turn <degrees>°]`. The turn is 360° unless the mechanism has less travel; less than 360° goes there and back. Old fields, `section` included, are accepted and ignored.
- `SKILL.md` (Render item, template, EXPLODE rule), `build-spec.md` (template, EXPLODE row, § Render), `solidworks.md` (Build, Render):
  - Colours: metal greys and black. Only the driven chain gets deep accents: driver part oxide red, rods or links steel blue, pins brass; sliding parts stay light metal. Parts that enclose the mechanism get `transparent 0.85`, used only while it runs. The saturated-hue and section sentences go.
  - Explode: parts that work inside a housing leave it along the turning axis, toward the camera, each far enough to end clear of the housing and of its neighbours. Never only radially, where they stay hidden.
- Tests for the new sequence and RENDER line; the cache and section tests go. `plugin.json` → 0.13.0.

**Check first** (before the rewrite): on a copy of `D:\Escritorio\testrun10.0skill` in the scratchpad, does the square window hold, and is the default scene bright enough? If the window can't be sized, use a centred square crop with the zoom reduced so that nothing is cut. If it is too dark, keep `light()` only.

**Tested on two models**, both copies, no rebuild: the radial, with its COLOURS, EXPLODE and RENDER lines rewritten by the new rules; and `docs/test-run-3` (single-cylinder engine), with its old RENDER line untouched, so nothing is tuned to the radial.

**Done when**
- Both GIFs render in one command each, with nothing cut off. The report gives the render times (0.12 took 6 min).
- One comparison PNG, stock row above ours: running, the last see-through to first explode frames in sequence, fully exploded. The worker corrects the look once against your words: not a toy, isometric, every part shown, no jump, inside visible. I check it, then you judge the GIF.
- `uv run --with pytest --with pywin32 --with pillow --with mcp --with jsonschema pytest` passes once with none skipped.

**Not in this run:** mates, part geometry, writing in `D:\Escritorio\testrun*`, a push.

**Defaults:** 600 px square → the size you accepted in the stock GIF · build.py renders the GIF itself → one exchange fewer per design · push → I ask after you judge the GIF.

**Mistakes fixed from seat #7's version**
1. Explode: it kept today's rule, which leaves the rods inside the crankcase in both rejected GIFs. No renderer change could have shown every part. Stock pulls them out along the crank axis.
2. Stills: it deleted `--stills`, but `build.py` calls it after every assembly and `solidworks.md` tells the agent to. `build.py` wasn't in its list of files to change.
3. Old specs: it removed `section` and also promised your proof folder would still render. That folder's spec uses `section`, so its own test would have failed.
4. Tests: its commands skip every renderer, assembly and `build.py` test when packages are missing, and still report a pass.
5. Colours: it allowed one accent "as in the stock run". Stock has red, blue and brass; grey rods inside grey see-through housings would not read.
6. Picture: 800 px wide from an 869 px high window leaves no smoothing, and no crop was specified. Its TIFF fallback finds the model by its white background, which the new look removes.
7. Turn angle: it became a constant, so a hinge would have been driven through a full circle.
8. Camera: the swing was optional and the view "isometric", but the stock GIF always swings the camera and isn't isometric while running.

**Cut by ponytail:** the PNG-or-TIFF trial (the stock GIF already proves PNG at 600 px) · easing inside each step (eight stop-and-go pulses) · the "one eased value" rule · the 150-lines-shorter gate (you don't see it; the report just states the count) · rebuilding the test copy · seat #7's cuts stand (vector directions, naming the DRIVER mate, labels, second look round).
**Go:** clears step 0, run 1 and its merge into main. Not a push.

ctx 55%
---
