# Final runs: verdict

Prompt (all runs): "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF of it running and exploding: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs, bolt heads, fillets and chamfers."

Each run used a fresh Opus subagent with the trials' wrapper, then "send". Run A used skill v0.6.0 (a70f7ed). It missed property 6, so the skill was tuned once (147e30c: "any part built around a revolve keeps that axis vertical"). Run B and the rerun A2 used the tuned skill. No CAD was built.

The bar is the ideal reply's six checkable properties ([trials/ANALYSIS.md § 4](../trials/ANALYSIS.md)).

| # | Property | A (v0.6.0) | B (tuned) | A2 (tuned) |
|---|---|---|---|---|
| 1 | Layout: assembly table, interfaces line, parts table with edges and feature counts, computed checks, ≤ 5 assumptions, ≤ 2 alternatives, build line | pass | pass (3 alternatives; one cell about 30 words) | pass |
| 2 | Display detail beyond the user's list, plus edges on every part | pass: 5 added (ring grooves, counterweights, prop hub, rocker boxes, tappet bosses) | pass: 5 added (rocker boxes, tappet blocks, nose bolt ring, prop hub, exhaust stubs) | pass: 5 added (rocker covers, exhaust stubs, prop driver and nut, mount lugs, ring grooves) |
| 3 | First reply survives "send" with no change turn; checks sweep the moving parts and test each detail on its host | **partial**: no change turn, but the spec quietly dropped a C1 chamfer shown in the table (it would touch the tappet bosses) | pass: values unchanged, only clearances re-measured larger | pass: values unchanged; unshown details (fork groove, screw positions) fixed in the spec |
| 4 | Size states what it is measured over, detail included | pass (head tops; Ø≈208 over the plugs) | pass (head tops; plugs point rearward) | pass (Ø200 over the outermost rocker-cover screws) |
| 5 | Build split by part, not staged for size | pass | pass | pass |
| 6 | Spec constructs the builder can build (one loop per sketch, no mid-plane, revolves on the front plane about part Y, pattern copies as `#k`) | **fail**: crankshaft revolved on the top plane about model Z, "built in assembly orientation" | pass: every revolve on the front plane; no mid-plane, no multi-loop | pass: every revolve on the front plane; no mid-plane, no multi-loop |
| | Render deliverable: COLOURS + RENDER in the spec, `outward along` explode | yes, 3 steps | yes, 3 steps | yes, 5 steps |
| | Lint (`*-lint.txt`) | 10/10 clean | 10/10 clean | 11/11 clean |

**Verdict: B and A2 meet the bar.** A's miss was the one the tuning targeted: the "turned parts stand vertical" rule didn't reach a crankshaft with webs. After the tune, both runs put every revolve on the front plane.

## Seen in the final runs but not part of the bar (for the next plan)

- **The renderer doesn't exist yet.** All three runs named `scripts/make_gif.py` as their last build step and flagged that it is missing. A separate run is moving and generalising `showcase/make_gif.py` against `docs/build-spec.md` § Render.
- **The explode is shallow.** A and B explode only the dress parts and the cylinders ("Pistons stay on their rods"). A2 also moves the pistons and the rear cover. None of the runs takes the rods or the crank out. The prompt's "exploding" doesn't say how far, and the skill has no rule on explode depth.
- **The tuned rule was read past the part file.** B and A2 also put the whole assembly nose-up (crank axis = Y), because "the engine lies nose-up, revolve convention". The rule only covers the part frame. This is harmless for an isometric GIF, but a showcase may want the installed attitude; the render's `view` could carry it instead.
- **Heads run to 19–22 features**, close to the per-part ceiling of about 25.
- **Spec writers chose their own output folders** (`c-specs`, `b2-specs`), and one wrote straight into the repo. The skill says nothing on where specs go, so the folders were renamed to `a2-specs` and `b-specs` here.
- **Lint doesn't know the new forms** (`#k`, `outward along`, COLOURS, RENDER) and still passes mid-plane. It reports clean on all of them, so lint is no evidence for property 6.

Cost per run (first reply + send, subagent tokens): A about 214k, B about 212k, A2 about 217k. Wall time 13 to 27 min.
