Status: approved 2026-12-10 · rev 1

---
## Plan 6 · Radial showcase: one prompt + "send" → model + GIF
**You'll be able to:** show "I typed this prompt and 'send'; this came back": a detailed 5-cylinder radial engine built in SolidWorks and its running-and-exploding GIF, with the session's own replies, specs, files and the cost (tokens, minutes) in `showcase/radial/`, linked from the README.
**Runs:** 2 sessions + 1 follow-up · **Needs from you:** a go, then typing "send" in the showcase session

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | pre-fixes | sonnet/medium + 1 opus subagent | ~15 | on go |
| 2 | showcase | opus/high main + sonnet subagent per part | the session's own | after run 1 merges and the weekly limit resets (21:00 Paris) |
| 3 | package (follow-up message to run 1's session) | sonnet/medium | ~20 | after run 2 |

#### 1 · pre-fixes
Two general SKILL.md rules the final runs showed missing; the showcase must run on the vanilla skill, so they land first:
- **Explode depth:** a rendered explode takes every non-ground instance out, in reverse assembly order, each far enough to clear its neighbours. The final runs left the rods and crank in.
- **Assembly builder:** the assembly is built and checked by its own subagent too, so the main session's context holds specs and reports, not ~90 mate calls.

Then tests, lint and `plugin validate --strict`, plus one fresh Opus first reply to the PROMPT.md prompt (no "send") to check that the explode row now takes everything out. Plugin 0.6.1.
**Done when:** the first reply's explode empties the crankcase, and the suite passes.

#### 2 · showcase
A plain session, no overseer rules in it: I start it in a worktree with the PROMPT.md prompt word for word as its first message, after `/vibe-modelling-skill`. You read the first reply and type **send** yourself, so the claim stays true. From there the session works alone: specs, one Sonnet subagent per part, the assembly, then `make_gif.py`. If auto mode asks you to approve a subagent, approving is not an intervention; anything else you type is, and run 3 records it.
**Done when:** every part and the assembly pass their EXPECT and the GIF exists.
**Cost guess:** Opus ~300–400k, Sonnet ~1M (11–15 parts × ~85k), 1.5–3 h, so it starts on a fresh weekly window.

#### 3 · package
In run 1's session: move run 2's outputs into `showcase/radial/` (first reply and send reply verbatim, specs, SLDPRT/SLDASM, GIF), write `showcase/radial/METHOD.md` (the prompt, what the session did, tokens per session and subagent, minutes, files, deviations, interventions), put the GIF at the top of the README's Showcase section. If the run went poorly, METHOD.md lists what to change in the orchestration instead of dressing it up.
**Done when:** the folder and README are in place and I've looked at the GIF myself.

**Defaults:**
- If the 72° `outward along` explode renders wrong, that's a `make_gif.py` fix and a re-render, no rebuild: CAD-proving it beforehand isn't worth a run.
- If run 2 stops on an error or the limit, I resume it with "continue" only; METHOD.md records it.
- The investigation-v05 items stay a separate plan.

**Cut by ponytail:** an installed-attitude rule (nose-up is fine for an isometric GIF), an output-folder rule (run 3 moves the files), a separate packaging session (run 1's warm session does it), a CAD proof of the oblique explode, a dry run of the showcase.
**Go:** clears runs 1–3, their merges into main, and the push after run 3 (once I've seen the GIF).

ctx 52%
---
