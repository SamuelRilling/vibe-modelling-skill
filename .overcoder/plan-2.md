Status: approved 2026-12-08 · Q1: user reviews turn1.md

---
## Plan 2 · Engine showcase
**You'll be able to:** show a GIF of a single-cylinder engine that the skill specified from a one-line prompt and SolidWorks built: the crank turns one revolution, then the engine explodes and collapses. The README carries the GIF, the prompt → spec excerpt and fresh gate-test evidence, ready for your Reddit posts.
**Runs:** 3, one after another (two drive the single SolidWorks) · **Needs from you:** a go now, then Q1 after run 1

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | engine-spec | sonnet/medium | ~35 | on go |
| 2 | engine-parts | sonnet/medium | ~40 | after Q1 |
| 3 | engine-assembly-gif | sonnet/medium | ~40 | after 2 |

#### 1 · engine-spec
**Builds:** fresh subagents given only `SKILL.md` answer six prompts: the 5 gate prompts from `docs/test-run-1.md` and "model a small single-cylinder engine I can animate turning over". Their verdicts go in `docs/test-run-2.md`, in the same format. The engine's turn-1 reply is kept word for word; after "send" with its defaults, it writes the part specs and the assembly spec to `showcase/engine/specs/`. **Done when:** every spec passes `lint_spec.py`, bore, stroke and rod length are the same parameter values in every spec that uses them, and test-run-2 has 6 rows judged by test-run-1's criteria. A failed gate is reported, not fixed.
**Q1** (after run 1) You read the engine's turn-1 reply and answer it as a user would: "send" or changes. *I'd pick reviewing it: it's your showcase, and your answer is the "after" in the before/after.*

#### 2 · engine-parts
**Builds:** every part from the approved specs, through the SolidWorks MCP, saved under `showcase/engine/`. **Done when:** each part meets its EXPECT line (bbox, counts, volume within 0.5 % of the hand calculation).

#### 3 · engine-assembly-gif
**Builds:** the assembly from its spec (mates, crank-angle driver, explode steps); `showcase/make_gif.py`, reusing the spike's API calls: one crank revolution, explode, hold, collapse, every frame zoomed to fit, Pillow GIF; a README Showcase section (GIF + prompt → spec excerpt) and the Status line updated to v0.4 with assemblies in. **Done when:** no interference at crank 0/90/180/270°, the GIF is ≤ 15 MB at 800 px wide, and you've watched it.

**Defaults:**
- Engine → ~50 cc air-cooled look, bore 40, stroke 40; no valves, carburettor or bolts.
- 6 parts (crankcase, finned cylinder with head, piston, con-rod, crankshaft, flywheel) instead of your ≈8: head merged into the cylinder, con-rod pinned straight into the piston. Doing 6 unless you say otherwise.
- GIF frames from Pillow, which is already installed; no ffmpeg.

**Cut by ponytail:** separate gate-test run (same mechanism as the engine prompt; merged into run 1) · piston-in-bore hand check (the interference check at four angles proves it) · separate README run (run 3 edits README anyway) · wrist pin and separate head (two parts nobody sees in a GIF)
**Go:** clears runs 1, 2, 3 and their merges into main; run 2 still waits for your Q1 answer. No push.

ctx 43%
---
