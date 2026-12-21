Status: proposed

---
## Plan 12 · Script the build, spend the savings on the result (rev 2)
**You'll be able to:** send a design and get the finished assembly and GIF without a stop caused by a tool limit, with the result looked at before the long render, and with more visible detail than stock, at or below stock's 29.1 M tokens.
**Runs:** 2 worker runs, then your proof run · **Needs from you:** a go, and SolidWorks open for runs 1 and 2

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | assembly-script ✎ | opus/high | ~40 | on go, SolidWorks open |
| 2 | part-script + results ✎ | sonnet/medium | ~45 (a script, an 11-part test, text edits) | after 1 is merged, SolidWorks open |
| 3 | proof run (you) | Opus main | — | after 2 passes its gate and you clear a push |

#### 1 · assembly-script
**Builds:** `scripts/build_assembly.py <assembly spec>`, which builds the assembly in SolidWorks with no AI in the loop:
- Inserts every component at a pose written in the spec, and fixes the ones without mates. PLACED now lists every instance except the ground part; for a moving part it is the pose at DRIVER 0°.
- ✎ Handles every mate the spec format allows: `concentric`, `coincident`, `distance <n>` and `parallel`, on axes, role planes and named faces. Axes are found by geometry. For a face, the feature name decides; a tie is an error, never a guess.
- Checks before mating that every mate already holds at the poses within 0.01 mm. A miss is reported by mate name and nothing is saved.
- ✎ After each mate, checks that no part left its pose; if one did, it tries the other alignment, then stops with the mate's name.
- DRIVER is an angle mate between role planes, so no part needs a drive flat. The turning sense is checked against EXPECT.
- At each angle in EXPECT: rebuild, interference, moving origins. Prints `PASS <file>` or each failing item with its value.
- ✎ A bought part needs its own SLDPRT in the folder; if it's missing, the script stops and names it.

**Text:** `SKILL.md` and `build-spec.md` get the PLACED change, and EXPECT angles that cover the mechanism's real travel. In `solidworks.md` the main session runs the script; the assembly builder, its tool list, the face-mate rules and the 90° DRIVER trick are deleted. ✎ `lint_spec.py` asks for the missing poses only when linting, so `make_gif.py` still renders older specs. ✎ `examples/pivot-v1` gets its pose line. ✎ The README's general version also leaves out the new scripts.
**Check first:** ✎ plane mates and a 0° angle mate through `AddMate5`, on two parts. They have worked once. If they fail, the run stops there.
**Done when:** all on copies, never the originals:
- The 0.8.2 radial engine (v1 spec, poses added, no drive flat) prints PASS: 46 components, 41 mates, no clashes, under 5 minutes; `make_gif.py` finds its driver.
- The same spec with one pin moved 0.3 mm fails and names the mate.
- ✎ The single-cylinder engine in `docs/test-run-3/` passes at 0/45/90°. It has distance and parallel mates and turns the other way.
- Touched tests pass, then the full suite once.

**Why opus:** new geometry matching; a wrong match gives a wrong model that looks right.

#### 2 · part-script + results
**Builds:** `scripts/build_part.py <steps.json>`, which runs a part's list of CAD calls in order through the same `solidworks-mcp` tools:
- Compares volume after each step that states one, and EXPECT at the end. Stops at the first refusal or mismatch, names the step, and saves only on PASS.
- ✎ Edges use the server's own selectors (`feature:<name>`, `+z:outline`), or a point on the edge where those can't pick it. Never an index.
- `--tools` prints the part tools' signatures from the server.
- `make_gif.py --stills`: start, quarter turn and fully exploded in one PNG.

**Text:** `solidworks.md`: one builder writes and runs the steps of all parts; the main session looks at the stills once and fixes what's wrong before the full render. `SKILL.md`: display detail starts from what a photo of the real object shows, and each item is either modelled or named in one "Left out" line. ✎ Explode: parts that share an axis leave along it in stack order, and none ends in front of or inside another. ✎ Version 0.9.0.
**Done when:** one Sonnet builder, given the 11 part specs of the 0.8.2 run, saves all 11 with EXPECT passing; the stills PNG of run 1's radial engine exists; touched tests pass, then the full suite once.
**Gate:** that builder uses ≤ 4 M tokens (the 0.8.2 run used 8.9 M). Over → the script is dropped and builders stay, at most 4.

#### 3 · proof run (you)
This prompt in a new empty folder: "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads. The wrist and knuckle pins are separate parts."

Expected about **14 M** tokens; only the first reply and the specs in that figure are measured. Judged on the result first: no stop for a tool limit, no clash, GIF at least as good as 0.8.2's, detail at least stock's.

**Defaults:**
- Specs stay the published format; the steps file is a by-product next to the part → yes
- A sliding driver (linear stage) → later, with the functional showcase that needs it
- Pushing 0.8.3 → waits for the push before run 3
- If you judge run 3 good: `showcase/radial/PROMPT.md`, README and METHOD get the new method and stats → yes

**Cut by ponytail:** a fourth run (the result edits ride with run 2) · a hinge as second test (test-run-3's parts exist) · a hand-kept tool table (the server prints it) · bbox checks per step · an explode overlap checker (one look at the stills covers it) · ✎ converting the old `showcase/engine` spec · ✎ modelling bought parts
**Go:** clears runs 1 and 2 and their merges into main. Run 3 and the push stay yours.

ctx 47%
---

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
