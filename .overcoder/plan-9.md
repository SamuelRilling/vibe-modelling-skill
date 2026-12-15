Status: ON HOLD 2026-12-15 · the user asked for a study, not build runs; re-plan from docs/study-optimal-skill.md (option B is dropped)

---
## Plan 9 · Lean skill: control-level cost, keep what the skill buys
**You'll be able to:** run the radial prompt with the skill for about the control's cost (≤ 30 M tokens, ≤ 60 min from prompt to GIF without waiting), and still get a working mechanism, no collisions over the cycle, and an approval step.
**Runs:** 2 worker sessions, then 1 test run by you · **Needs from you:** a go; SolidWorks free for run 2; you run run 3
**Basis:** [docs/investigation-cost.md](../docs/investigation-cost.md), option A.

| # | Run | Model | Turns | CAD | Starts |
|---|---|---|---|---|---|
| 1 | lean-skill | sonnet/high, fresh worktree | ~30 | no | on go |
| 2 | lean-cad | sonnet/high, fresh worktree | ~45 | yes | after 1 is merged |
| 3 | lean-test | your session: Opus main, plugin 0.7.0, same prompt, empty folder outside the repo | — | yes | after 2 is pushed and the plugin is updated |

#### 1 · lean-skill (0.7.0, no CAD)
- **Handoff:**
  - Builders load only a fixed `select:` list of tools. SKILL names it: part tools and assembly tools.
  - The main session acts only on a FAIL. A PASS report is final, with no re-checks.
  - Builders batch independent calls in one message.
- **Assembly:** mate only what moves (the driven chain and its pins). Static parts are inserted fixed at computed transforms; EXPECT mate counts follow. This is written as a rule now, and run 2 tests it before release.
- **Checks:** numeric work for the first reply and the specs runs in scripts that print results only. Clearance over the cycle is checked in CAD on the built assembly at 8 crank angles (`check_interference`). The pre-send sweep stays only as a quick check on the written shapes.
- **Look:**
  - COLOURS default to realistic materials; translucency only where the inside must show.
  - The Ceiling allows a two-sketch loft, which the control proved.
- **Folded in from plan 8 run 1:**
  - lint errors on mid-plane and both directions;
  - the circular-pattern and exact-corner rules;
  - files go in the working folder;
  - METHOD.md line 9.
- Done when pytest, lint and `plugin validate --strict` pass, and SKILL.md is no longer than it was (318 lines).

#### 2 · lean-cad (`make_gif.py`, CAD)
- **Fixed parts:** on a two-part test assembly (one fixed part, one mated part), check that `make_gif.py`'s explode moves the fixed part. If it can't, the rule in run 1 becomes "one rigid sub-assembly per repeated static group", and SKILL is amended.
- **Render speed:**
  - Time the per-frame steps on `showcase/radial/build/radial5-engine-v2.assembly.txt`.
  - Render each distinct pose once.
  - Then cut the biggest measured cost. If the rebuild dominates, switch to posing in SolidWorks (read the component transforms, no image capture) plus rasterizing the exported meshes in Python (numpy, through `uv run`). Frames stay true to the mates.
- Done when the radial v2 re-render takes ≤ 15 min with frames matching by eye. Then push.

#### 3 · lean-test (you, when tokens are back)
- Disable nothing; update the plugin to 0.7.0. Use the same prompt in a new empty folder outside the repo. Send "Send" after the first reply.
- Afterwards I run `stats.py` on the transcript and add a column to `control-comparison.md`.
- **Pass:** ≤ 30 M tokens; ≤ 60 min from prompt to GIF without your read time; all EXPECT pass; the crank turns in SolidWorks; no interference at 8 angles.
- **If it misses:**
  - Option B (single agent) is run only if A misses on time but not on tokens.
  - Option D (no skill plus a prompt suffix) is run if A misses both. If D matches A, the skill shrinks to a first-reply skill (E).

**Cut by ponytail:**
- **Batching several parts per builder.** It saves hand-backs but grows the builders' context: about a wash.
- **A Sonnet main session (C).** Test it only after A has a baseline.
- **Trimming the design-intent rules.** Wait until a lean run shows which ones a strong builder doesn't need.
- **Cutaway and camera moves in the GIF.** Only if the Python rasterizer lands in run 2, and then as one RENDER field.
- **`geometry.py solid`, the spec-set check, the builder contract.** Still no evidence; see investigation-v05.
- **Plan 8 as a separate plan.** Its runs are folded in above.

**Go:** clears runs 1–2, their merges, and the push after run 2. Run 3 is yours.

ctx ~55%
---
