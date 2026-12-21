Status: proposed

---
## Plan 12 · Script the build, spend the savings on the result
**You'll be able to:** send a design and get the finished assembly and GIF without a build stop caused by a tool limit, with every result looked at before the long render, and with visibly more detail than stock, at or below stock's 29.1 M tokens.
**Runs:** 2 worker runs, then your proof run · **Needs from you:** a go, and SolidWorks open for runs 1 and 2

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | assembly-script (CAD) | opus/high | ~40 | on go, after sw-patch-083 is merged; SolidWorks open |
| 2 | part-script + results (CAD) | sonnet/medium | ~45: a script, an A/B on 11 parts, six text edits | after 1 merged; SolidWorks open |
| 3 | proof run (you) | Opus main | — | after 2 passes its gate and you clear a push |

### Findings (measured in transcripts, seat #5, 2026-12-21)

**CAD calls don't fail more with the skill; failures cost more.**

| Run | CAD calls | Refused | What a refusal cost |
|---|---|---|---|
| Stock | 245 | 4 (+ SolidWorks not running) | the same agent worked around it in its next message |
| 0.6.3 | 514 | 12 (+ not running) | builder retries, an assembly delta |
| 0.8.2 | 323 | 5 | one stop that reached you, 3.1 M of builder rework |

The same three refusals come back in every skill run:
1. `add_circular_pattern` off the Z axis: 7 refusals over three runs (stock hit it too). Our 0.8 rule was wrong. Fixed in 0.8.3.
2. Angle mate at 0°: both full runs.
3. Mates to reference planes: the specs ask for them (16 of 41 in 0.8.2), the MCP has none. The builder improvises with faces, and mirrored solutions are then deleted and redone.

**Finding 2, the main session's wakes.** Claude Desktop runs every builder in the background, so each one costs the main session two messages at 200–225 K context: one to launch it, one only to end the turn. 7 part builders: 14 messages, 3.0 M, plus 8.9 M in the builders themselves. No rule can switch this off; fewer hand-offs can.

**Nobody looks.** Stock looked at 4 screenshots and 3 rounds of previews and corrected framing and clipping. The 0.8.2 run looked at 3 frames after a 14-minute render. The explode shows it: the master rod rises into cylinder 1, pistons cover tubes and rods.

**Less detail than stock.** One rocker plate and one plug per cylinder, a prism-shaped case; stock had rocker boxes, two plugs, a conical nose, a prop hub.

**Limits found on the way:** EXPECT always checks 0/90/180/270°, which is wrong for anything that doesn't turn fully (a hinge, a clamp).

#### 1 · assembly-script
**Builds** `scripts/build_assembly.py <assembly spec>` (COM, the same way as `make_gif.py`; no LLM in the loop):
- Spec change: PLACED lists every instance except the ground part. One that has mates is a moving part, and its line is its pose at DRIVER 0°. `lint_spec.py`: every non-ground instance has a PLACED line; the error "placed fixed and also has mates" goes.
- Inserts all components at their poses, fixes the ones without mates.
- Mates resolve by geometry: `axis concentric axis` = the pair of cylindrical faces that are coaxial at the poses (the feature name only breaks a tie); role planes = the component's own three reference planes, found by order, never by name.
- Before mating: every mate must already hold at the poses within 0.01 mm. One that doesn't is reported by name with its error, and nothing is saved.
- DRIVER = an angle mate between two role planes, so no part needs a drive flat; flipped if the origins at the second angle come out mirrored.
- At each DRIVER angle in EXPECT (whatever angles the spec lists): rebuild, interference, moving origins. Prints `PASS <file>` or each failing item with its value.
- `SKILL.md`, `build-spec.md`: the PLACED change, EXPECT angles cover the mechanism's real travel. `solidworks.md`: the main session runs the script itself; the assembly builder, its tool list and the face-mate rules go.

**Done when:** on a copy of the 0.8.2 run's v1 spec (crankshaft without the flat, role-plane mates, poses added) it prints PASS: 46 components, 41 mates, origins within 0.01 mm, no clashes, in under 5 minutes; `make_gif.py` finds its driver; a copy with one pin moved 0.3 mm fails and names the mate; the single-cylinder engine from `showcase/engine/` (parts copied, poses added, angles 0/45/90°) passes too; touched tests pass.
**Why opus:** new geometry matching over COM; a wrong match gives a wrong model that looks right.

#### 2 · part-script + results
**Builds** `scripts/build_part.py <steps.json>`: runs a part's list of MCP calls in order through `solidworks-mcp` over stdio (the public tools). It compares volume after each step that states it, and EXPECT at the end; it stops at the first refusal or mismatch, names the step, and saves only on PASS. Edges are named by a point on them, never by index.
- `solidworks.md`: how to write steps (`build_part.py --tools` prints the part tools' signatures from the server itself); one builder writes and runs the steps of all parts, and the main session does it itself where there are no subagents.
- `make_gif.py --stills`: turn 0°, a quarter turn, fully exploded, in one PNG. The main session looks at it once and fixes what is wrong before the full render.
- `SKILL.md`: display detail starts from what a photo of the real object shows (silhouette, then sub-assemblies, then fasteners); each goes in the Parts table or in one "Left out" line. Explode: parts of one arm leave along that arm, in stack order, and no part ends in front of or inside another.

**Done when:** one Sonnet builder, given the 11 part specs of the 0.8.2 run, saves all 11 with EXPECT passing; the stills PNG of run 1's assembly exists; touched tests pass.
**Gate:** that builder uses ≤ 4 M tokens (now 8.9 M, plus 2.6 M of the 3.0 M wakes saved). Over → the script is dropped and builders stay, at most 4 of them.

#### 3 · proof run (you)
This prompt in a new empty folder: "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads. The wrist and knuckle pins are separate parts."

 Projection (*est.*): reply 0.9 (measured) + specs 1.9 (measured) + parts ≤ 4.8 + assembly 0.6 + stills 0.6 + render and delivery 1.0 ≈ **14 M**, leaving about 15 M under stock for more detail. Judged on the result first: no stop for a tool limit, no clash, GIF at least as good as 0.8.2's, detail at least stock's.

**Defaults:**
- Specs stay the published format; the steps file is a build by-product next to the part → yes
- A sliding driver (linear stage) → later, with the functional showcase that needs it
- Pushing 0.8.3 → waits for the push before run 3
- After run 3, if you judge it good: `showcase/radial/PROMPT.md`, the README and METHOD get the new method and stats → yes

**Cut by ponytail:** a fourth run (the results edits ride with run 2) · resolving mates by feature name (geometry finds them) · modelling a hinge as second test (the single-cylinder engine's parts exist) · a hand-kept tool table (the server prints it) · bbox checks per step · an overlap checker for the explode (one look at the stills covers it) · a sliding driver
**Go:** clears runs 1 and 2 and their merges into main. Run 3 and the push stay yours.
---
