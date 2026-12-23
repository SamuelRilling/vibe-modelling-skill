Status: approved 2026-12-23 (rev 3: the user's go on rev 2 with a correction, "correct this and send the runs in series directly"; step 0 done)

---
## Plan 17 · A GIF at least as good as the stock SolidWorks one, for any design (rev 3)
**You'll be able to:** send any design and get, from the one build command, a GIF with SolidWorks' own look: you see the motion, then every part.
**Runs:** 1, after step 0 · **Needs from you:** nothing more

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 0 | build fixes onto main | overseer | — | done: 287eccb, 2b66cf6; 21 tests pass, none skipped |
| 1 ✎ | gif-stock-look | opus/high | ~45 | now |

✎ **What changed from rev 2 (user, 2026-12-23):** no camera style, colour scheme or explode direction is written for an engine. Two kinds of decision, kept apart:
- **Fixed in the renderer**, because it is the same for every design: SolidWorks' own scene, size, frame counts, order, fade, zoom to fit, no jumps. Nobody chooses these, so they cost no tokens.
- **Chosen by the agent for each design**, in spec lines it already writes: where to look from, which parts are see-through, colours, explode directions. It knows the design it just made, so it reads and scans nothing extra. The skill states the goal of each choice in one sentence, with no part names and no recipe.

#### 1 · gif-stock-look
**Why opus/high:** it rewrites the SolidWorks renderer and judges a picture against a reference.

**Builds**
- `scripts/make_gif.py`: one session, no cache.
  - Look: the document's own scene, lights and shadows; planes, axes, origins and sketches hidden. Edges on, except while any part is see-through.
  - Frame: a square document window, zoom to fit, `SaveAs3` PNG, 600 × 600, one palette per frame.
  - Sequence: motion 36 frames → see-through parts fade to solid 5 → explode 48 shared between the steps → hold 1 s → back, every second explode frame → fade → loop. A stage the design doesn't have is left out.
  - ✎ Camera: whatever the RENDER line says. With a second direction it moves smoothly there during the explode.
  - Stills sheet cut from the GIF's own frames.
  - Deleted: frame cache, `--stills`, TIFF capture, `trim`/`place`/`crop_box`, `stage`, `light`, section.
- `scripts/build.py`: a passing assembly with RENDER ends with the GIF and the stills sheet.
- ✎ `scripts/lint_spec.py`: `RENDER: <file>.gif [· view <name or from (x, y, z)> [to (x, y, z)]] [· turn <degrees>°]`. No view = isometric; no turn = 360°; less than 360° goes there and back. Old fields are accepted and ignored.
- ✎ `SKILL.md`, `build-spec.md`, `solidworks.md`: one sentence per choice, shorter in total than today:
  - view: the direction where this design's motion reads best; a second one if the separated parts read better from elsewhere;
  - `transparent`: on parts that hide the motion, as much as it needs; it applies only during the motion;
  - colours: the real materials; a deep, unsaturated accent only where moving parts would otherwise blend together;
  - explode: each part leaves the way it would be taken out, and ends in the open, not inside or behind another.
- Tests for the new sequence and RENDER line. `plugin.json` → 0.13.0.

✎ **Tested on two unlike models:** a copy of the radial (its stock GIF is the reference) and a small hinged box with a lid, a new design with limited travel and nothing hidden, built from part files by the one command.

**Done when**
- Both GIFs come out of one command each, nothing cut off, render times reported.
- A comparison PNG against stock for the radial, plus the box's stills. One look correction, then I check, then you judge.
- The full suite passes once with none skipped.
- ✎ No engine word and no part name in any rule or renderer constant; the three docs' render text is shorter than on main.

**Not in this run:** mates, part geometry, writing in `D:\Escritorio\testrun*`, a push.
**Cut by ponytail:** ✎ rev 2's tilted front/right/top cameras, fixed 0.85 see-through, red/blue/brass colour scheme and "along the turning axis" rule · an automatic check for hidden parts (the agent already looks at the stills once) · a script that searches for the best view.
---
