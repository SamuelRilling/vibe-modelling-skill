Status: approved 2026-12-21 (run 1 built and merged; run 2 changed in rev 5, needs a go in the next seat)

---
## Plan 12 · One script in, one report out (rev 5)
**You'll be able to:** send a design and have it built, checked and rendered through one command instead of hundreds of CAD calls, with every failure in one report, the result looked at before the long render, and more visible detail than stock.
**Runs:** 2 worker runs, then your proof run · **Needs from you:** a push after run 2, and the proof run

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | cad-script: parts, stills, skill text | sonnet/medium | ~40 | on go, SolidWorks open |
| 2 | assembly-script | opus/high | ~40 | after 1 is merged, SolidWorks open |
| 3 | proof run (you) | Opus main | — | after 2 passes and you clear a push |

#### 1 · cad-script
**Builds:** `scripts/build.py`. The AI writes each part as a short Python file: parameters, then the server's own tool calls by name (`add_plane(...)`, `add_revolved_profile(...)`). One command builds all of them:
- Dry pass first, without SolidWorks: every call in every file is checked against the server's tool list. All mistakes come back together, each with the right signature.
- Then it builds through the same `solidworks-mcp` server, started by the script. A failed part doesn't stop the others.
- Output: `PASS <file>` per part. A FAIL gives the step, the server's error, the volume after each step, and the part's cylinders and flat faces, so the fix needs no second look.
- `expect(bodies, bbox, volume)` is a step like any other, so a volume can be checked before the chamfers, where it can be computed (tolerance 0.1 %). The part is saved only on PASS.
- A rerun builds only parts whose file changed.
- Edges: the server's selectors (`feature:<name>`, `+z:outline`), or one or more `list_edges` filters (feature, box, minimum length) that the script turns into indices at build time. Never an index in the file.
- Part files can import a `params.py` next to them: shared sizes and the motion maths. A change there rebuilds every part.
- One PNG with a picture of every part built (the server's `screenshot`, joined with Pillow).
- `make_gif.py --stills`: start, quarter turn and fully exploded in one PNG.

**Text:**
- `SKILL.md`: the main goal at the top (as few exchanges with the CAD program as possible: decide everything, send it whole, answer only what failed). Display detail starts from what a photo of the real object shows; each item is modelled or named in one "Left out" line. Explode: parts that share an axis leave along it in stack order, and none ends in front of or inside another.
- `solidworks.md`: the main session writes the part files and runs the command, in the foreground. All files and the command go out in one message; `params.py` starts as the check script of the first reply. The part file replaces the text part spec here (your ruling on Q1); text specs stay for other CAD programs and on request. The parts picture is looked at once, together with the stills. It holds the part tools' signatures, with a note where one isn't obvious. The part builders, their schema list and their rules go.
- README: the main goal, and the general version leaves the new script out.

**Check first:** replay the 0.8.2 link rod's own calls through the server from plain Python, before writing the tool. If the volume isn't 3029.0 mm³ before the chamfers, the run stops there.
**Done when:** a fresh Sonnet subagent, given only the skill folder and the 11 part specs of the 0.8.2 run, gets 11 PASS; two files with one planted mistake each are both reported without SolidWorks (kept as a test); the stills PNG of the 0.8.2 engine exists; touched tests, then the full suite once.
**Gate:** that subagent uses ≤ 2.5 M tokens (0.8.2: 8.9 M). Over → stop and report the numbers.

#### 2 · assembly-script
**Builds:** `build.py` also takes the assembly spec, so parts, assembly, checks and stills are one command:
- Inserting, placing, interference, motion and saving use the server's tools. Only the mates go through COM, because the server can't mate planes or make a 0° angle.
- PLACED lists every instance except the ground part; for a moving part it is the pose at DRIVER 0°. Parts without mates are fixed.
- Mates: `concentric`, `coincident`, `distance <n>`, `parallel`, on axes, role planes and named faces. Axes are found by geometry. For a face, the feature name decides; a tie is an error, never a guess.
- Before mating, every mate must hold at the poses within 0.01 mm. All misses are reported together, and nothing is saved.
- After each mate no part may have left its pose. A `distance` or angle mate that mirrored is flipped once; anything else stops with the mate's name.
- DRIVER is an angle mate between role planes, so no part needs a drive flat; its turning sense is checked against EXPECT.
- At each angle in EXPECT: interference and moving origins.
- ✎ Speed: a call takes about 2.5–4 s in SolidWorks (11 parts: 7.8 min). Measure one insert and one placement first; try holding SolidWorks' `CommandInProgress` for the whole build (the server's own notes say it made COM calls 100 times faster). Keep it only if the volumes and poses stay the same.
- ✎ A rerun never overwrites a part or assembly that was changed in SolidWorks after the script saved it: it says so and leaves the file alone.
- ✎ The server's own log lines ("Processing request…") no longer reach the output.

**Text:** `SKILL.md` and `build-spec.md`: the PLACED change, and EXPECT angles that cover the mechanism's real travel. `solidworks.md`: the assembly spec is written by a script that imports `params.py`, so poses and repeated mates are never retyped; the assembly builder, its tool list, the face-mate rules, the 90° DRIVER trick and the subagent section go. ✎ Volume checks stand before the chamfers, always (run 1's tester dropped one by chamfering early). ✎ A build that takes minutes: start it once and wait for its notice, never sleep or poll. ✎ The argument notes cover what run 1's tester had to look up in the server's code (edges, sketches, faces, patterns). `lint_spec.py` asks for missing poses only when linting, so `make_gif.py` still renders older specs. `examples/pivot-v1` gets its pose line. Version 0.9.0.
**Check first:** plane mates and a 0° angle mate through `AddMate5`, on two parts. They have worked once. If they fail, the run stops there.
**Done when:** all on copies:
- The 0.8.2 radial engine (v1 spec, poses added, no drive flat) prints PASS: 46 components, 41 mates, no clashes; `make_gif.py` finds its driver. ✎ Report the time: 5 minutes is the aim, not a gate. ✎ `parts.png` is looked at once (its last layout fix has not run in SolidWorks).
- The same spec with one pin moved 0.3 mm fails and names the mate.
- The single-cylinder engine in `docs/test-run-3/` passes at 0/45/90° (distance and parallel mates, opposite turning sense).
- Touched tests, then the full suite once.

**Why opus:** geometry matching; a wrong match gives a wrong model that looks right.

#### 3 · proof run (you)
This prompt in a new empty folder: "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads. The wrist and knuckle pins are separate parts."

Estimate: about **5 M** tokens (first reply 0.9 measured, then ~15 messages at ~215 K). Earlier estimates missed by up to 2.5×, which would still be under half of stock. Judged on the result first: no stop for a tool limit, no clash, GIF at least as good as 0.8.2's, detail at least stock's.

**Defaults:**
- A sliding driver (linear stage) → later, with the functional showcase that needs it
- Pushing 0.8.3 → waits for the push before run 3
- After the proof run: a faster render (now ~14 min), and the parameters as SolidWorks global variables
- The proof run's session has your leaner setup, so it is compared with stock on messages and CAD exchanges too, not only on tokens
- If you judge run 3 good: `showcase/radial/PROMPT.md`, README and METHOD get the new method and stats → yes

**Cut by ponytail:** picking edges by a point (the server's own filter does it) · a parameters format (`params.py` is plain Python) · a `--tools` command (it costs an exchange; the signatures are 2 K characters in `solidworks.md`, and the dry pass catches a changed server) · the JSON steps format (Python already has parameters, maths and loops) · the part-builder subagent · expected volumes per step (the server returns them anyway) · own code for inserting, interference and motion (the server has it) · retrying every mate's alignment · trimming what the skill reads at the start (saves ~0.1 M, *est.*) · a faster render (no AI in that loop) · a hinge as second test · an explode overlap checker · modelling bought parts
**Go:** clears runs 1 and 2 and their merges into main. Run 3 and the push stay yours.

ctx 73%
---

### Audit of rev 2 (seat #6, 2026-12-21)

Measured in the 0.8.2 run's transcripts:
- 322 CAD calls held 32 K characters of commands. The builders that sent them used 20.2 M tokens.
- The crankshaft: about 14 commands, 1.30 M tokens.
- Every builder message costs at least 59 K tokens before any work; every main-session message after "Send" 155–253 K. So an exchange costs its whole context, and its content is almost free.
- The part tools' schemas are 25 K characters; their signatures are 2 K [ran].
- `solidworks-mcp` started from plain Python: 2.1 s, 88 tools, calls answered, SolidWorks closed [ran]. The current `mcp` client (2.x) names the field `input_schema`, not `inputSchema`.
- Main session: 20 of its 48 messages only launched a builder or ended the turn after that, 4.4 M tokens.

Rulings on rev 2:

| Rev 2 item | Ruling | Why |
|---|---|---|
| Parts from a steps file | keep the idea, now Python | a changed size is one edited value and a rerun |
| One Sonnet builder writes the steps | cut | the main session already holds every value; a hand-off is 2 wakes plus a second reading |
| Stop at the first failure | changed: per part, never for the whole build | one report with all failures is one exchange |
| Text part spec, then steps | Q1 | the same content written twice |
| `--tools` | cut, signatures in solidworks.md | one exchange costs ~100 times the text |
| 4 M gate | 2.5 M | 11 parts now go in a few exchanges |
| Assembly script does its own inserts and clash checks | cut | the server has them, tested |
| Pose check, named-face mates, plane DRIVER, stills, photo-based detail | keep | they remove the failures and the weak look of 0.8.2 |
| Order: assembly first | swapped | the part script is simpler and proves the channel |

Run 1 result (2026-12-21): 11 of 11 PASS on the first build, no fix round, 1.76 M tokens in 16 messages (0.8.2: 8.9 M, plus 3.0 M of main-session wakes). Of those messages, 4 read the script or the server's code and 4 waited for the build.

Double-check of the risks (0.8.2 builders' calls, 2026-12-21):
- Late feedback: 2 of 11 parts needed a correction while building (crankshaft web off-centre, cylinder pattern axis). The bounding box and the server's refusal would have caught both, so expect 1–2 fix rounds. Not caught by EXPECT: a hole or detail in the wrong place, since bodies, box and volume stay the same. Hence the parts picture.
- First files right: 5 of 7 builders asked for edge numbers before a chamfer or fillet, so a file written in one go needs edge filters. A full circle has no ends in `list_edges`, so a point can't name it; a box around it can.
- Unproven in CAD: still true, SolidWorks was closed. Hence run 1's check first.

Pipeline by phase, tokens and messages (stock 3202bc5a, 0.8.2 797b4c76 with its builders):

| Phase | Stock | 0.8.2 |
|---|---|---|
| Design | 1.2 M, 9 msgs, 6 min | 0.9 M, 7 msgs, 8 min |
| Specs | none | 1.9 M, 10 msgs |
| Parts | 18.3 M, 95 msgs, 17 min | 11.9 M (main 3.0, builders 8.9), 15 min |
| Assembly | 4.1 M, 16 msgs, 2 min, no mates | 9.2 M, 10 min, plus 4.5 M for the drive-flat fix |
| Render, deliver | 5.5 M, 19 msgs, 21 min | 1.75 M, 7 msgs, 15 min |

Stock fixed its design in one message (21 K output), then used 95 messages to enter the parts; 44 of those held one CAD call and nothing else.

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
