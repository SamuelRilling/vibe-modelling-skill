Status: approved 2026-12-08 (user's words: docs + skill rules from method/wasted effort + skill gap fixes, colour + GIF regen, push, handoff)

---
## Plan 3 · Skill v0.5 and coloured GIF
**You'll be able to:** use a skill that writes specs needing no correction round (shared names, volumes, delta EXPECT, assembly template) and hands builders rules that avoid the wasted runs; post a GIF with distinct part colours. Then everything is pushed and a handover is ready.
**Runs:** 2 in parallel, then push and handover · **Needs from you:** nothing (cleared in your message)

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | skill-v05 | sonnet/medium | ~45 | on go |
| 2 | gif-colour | sonnet/medium | ~25 | on go, parallel with 1 |

#### 1 · skill-v05
**Builds:** SKILL.md rules for test-run-2 findings 1–12 and the METHOD lessons as instructions (absolute bbox coordinates and volume in every EXPECT, a measured motion check in assembly EXPECT, DRIVER rotation sense, one direction per EXPLODE step, an assembly spec template, a builder-handoff block); lint accepts math functions; build-spec.md, README, test-run-2, METHOD fix column; plugin 0.5.0. **Done when:** tests pass, every example and engine spec lints, and one skill-only subagent re-run of the engine prompt + "send" gives lint-clean specs with one name per shared parameter and volumes, with no correction message (docs/test-run-3.md). **Why ~45:** many small text edits plus one subagent round.

#### 2 · gif-colour
**Builds:** a distinct appearance per part set in `make_gif.py` (block stays transparent), `engine.gif` regenerated, METHOD output line updated. **Done when:** GIF ≤ 15 MB, 800 px wide, parts distinguishable in 3 sampled frames.

**Defaults:** palette → restrained machined-metal tones, moving parts contrasting with the block.
**Cut by ponytail:** cross-file lint check (the failure was different names, which lint can't see; the naming rule fixes it) · turn budgets in the skill (orchestration, not skill content; in LOG Tips) · "turned parts in own frame" (already in Conventions) · explode "then" ordering in the GIF (nobody notices)
**Go:** clears runs 1, 2, their merges into main, the push to origin/main and the handover.

ctx 68%
---
