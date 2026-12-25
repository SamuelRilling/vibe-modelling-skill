Status: approved 2026-12-25

---
## Plan 18 · The final version (0.14.0)
**You'll be able to:** send a design and have it build the first time, faster, with the mechanism visible in the GIF; and give any agent on any CAD program the same design rules by copying two files.
**Runs:** 3, one after another · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | final-scripts | opus/high | ~70 | on go |
| 2 | final-text | opus/medium | ~40 | after 1 |
| 3 | old-files | haiku/low | ~8 | after 2 |

#### 1 · final-scripts
**Builds** (each fault and speed fix was tested on its own in SolidWorks, `final-audit.md`; the bench proves them together):
- **What moves is a list.** `FREE:` (read by nothing) becomes `MOVES: <instance>, ...`. Those instances are free, all others are fixed at their pose. The dry pass rejects a moving part without a mate and a mate between two fixed parts. `static_but_mated` goes.
- **Colours** are written twice. A colour that still fails is a warning in the report, never a stop.
- **See-through** is a mark without a number (`· see-through`); the renderer uses 0.85.
- **Checked before anything is built:** material names, against the server's own list (skipped when the part names its own database); a file of the same name open from another folder.
- **Faster:** all parts inserted in one call (59 s → 1.3 s for 40), driver angles set directly (3.4 → 0.85 s each), explode by presentation transforms instead of SolidWorks explode steps (that code goes).
- **Test bench**, one command, no agent: `tests/bench/`. Four models: the radial engine of proof run 3, with its pistons mated to the barrels (the case that failed twice); a hinge; a long crank-slider with a bought bearing; a static stack with one disc per material the skill lists.

**Done when:** all four bench models build and give a GIF with no FAIL or warning, the overseer has looked at the four stills sheets, assembly and GIF of the radial are faster than 0.13.0 on the same machine (measured first), and the full suite passes with none skipped.
**Why opus/high, ~70 turns:** SolidWorks calls that fail silently, four real builds, and it has to be right in one go.

#### 2 · final-text
**Builds:**
- **`SKILL.md` = the general skill.** Only what holds for any agent and any CAD program: how to describe a part, proposals, modes, checks, defaults, design intent, conventions, interfaces, and the plain feature list as handoff, with its example. One line at the top is the switch: with SolidWorks through `solidworks-mcp`, also read `solidworks.md`; otherwise ignore it and the build scripts.
- **`solidworks.md` = everything SolidWorks**, including the one remaining copy of the assembly format and the render lines. Nothing in either file assumes Claude; what is Claude's (the plugin files) stays outside them.
- **General version = `SKILL.md` + `scripts/geometry.py`.** One README row. No second folder, no build, nothing to maintain.
- **A complete worked example** in the skill folder: the bench's hinge (sizes, part files, the script that writes the assembly, the command), so it is tested and can't go stale. "Run the scripts, don't read them", plus the four things agents looked up in the code: how a mate finds its axis, explode directions, pattern copies, poses. See-through goes on every fixed part between the camera and a moving one.
- Deleted: `build-spec.md`, its duplicated rules, "For builder authors", the DELTA syntax, the checker for text part specs, and `examples/`.
- README: what the skill is for (native SolidWorks files with real mates; 3D Builds is the easier choice when you only want a 3D model), install, status, test command.

**Done when:** one fresh agent that sees only the skill, given a small mechanism unlike the example, gets PASS on the first build and a GIF without opening a script; what it stumbles on is fixed once. The two general files, copied alone, have no dead link and nothing they need from SolidWorks or Claude beyond the one switch line. Touched tests pass.
**Why opus:** this text is what every future run follows.

#### 3 · old-files
**Builds:** deletes from the repo (git keeps them): `docs/investigation-*.md`, `docs/study-optimal-skill.md`, `docs/subagent-pilot*`, `docs/test-run-*`, `showcase/spike/`, `showcase/explode_spike.py`, and the links to them; about 4.5 MB. Both showcases stay until a new one replaces them.
**Done when:** no link in the repo points to a deleted file.

**Afterwards:** I ask for your yes to push, then you run the radial prompt once as confirmation. Target: near run 1 (4.7 M tokens, 25 messages, first-try PASS). It is a target, not a measurement.

**Defaults:** general version → the feature list and all design rules stay, only the checker script and the DELTA syntax go; a change is described in plain words · version → 0.14.0 · bench → run before a release, up to ~20 min, in the background · assembly format → unchanged except `MOVES` and `see-through`, so a 0.13 assembly spec needs those two lines edited to be rebuilt.
**Cut by ponytail:** measuring which parts hide the motion (the agent marked the three that hide most and missed only the pushrod tubes; one sentence in the text covers that) · automatic explode distances (unfinished, and the agent's own numbers worked) · a picture test before the build (a failed GIF is remade alone, without a rebuild) · a separate example next to the bench's hinge · a second test agent for the general version · speeding up the mates (untested)
**Go:** clears runs 1–3, including the deletions listed in 2 and 3, the test agent in run 2, and the merges into main. Not the push.

ctx 46%
---
