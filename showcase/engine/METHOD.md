# How the engine showcase was made

From one sentence to a mated, animated SolidWorks assembly, with no human editing of the specs or the CAD. This file is the recipe and the numbers, so the run can be repeated and judged.

## Pipeline

| Step | Who | Input → output |
|---|---|---|
| 1. Spec | A Sonnet subagent given only `SKILL.md` | The prompt below → [turn 1](turn1.md) (proposals, assumptions, "Send now or change anything?") |
| 2. Change | The user, through the same subagent | "Change: add a flywheel (your alternative 2) and cooling fins on the cylinder." → [turn 3](turn3.md), then "send" → [specs](specs/) |
| 3. Parts | A Sonnet session with the `solidworks-hjbaard` MCP | Each part spec → `.SLDPRT`, checked against its EXPECT line (bbox, counts, volume) |
| 4. Assembly + GIF | A Sonnet session with the MCP + win32com | Assembly spec → `.SLDASM` (mates, driver, explode), [make_gif.py](../../skills/vibe-modelling-skill/scripts/make_gif.py) → [engine.gif](engine.gif) |

The prompt: "model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts."

Before the spec existed, two groundwork runs proved what the pipeline needs: [explode_spike.py](../explode_spike.py) (exploded views and angle-mate stepping work through the SolidWorks 2020 API) and the assembly spec format in [build-spec.md](../../skills/vibe-modelling-skill/build-spec.md#assembly-spec).

## Orchestration

- One overseer session (Opus, high effort) planned, wrote the briefs, verified and merged; it wrote no code. Each step ran as its own Sonnet session (medium effort) in its own git worktree, merged after review.
- **Skill-only subagents.** The spec agent got the text of `SKILL.md`, one line saying it has no tools, and the user's words, nothing else: no values, no hints. The worker relayed messages and saved replies verbatim. That keeps the showcase honest: the specs are the skill's own.
- **Builders never edit specs.** Anything that could not be built literally was done the nearest equivalent way and logged in [build-notes.md](build-notes.md). A change to an interface (bore, pin, origin) was a stop, not a decision.
- **EXPECT is the gate.** Every part spec carries bbox, counts and volume; the assembly spec carries component and mate counts, no interference at 0/90/180/270° and the piston height at those angles. Volumes were also checked independently (`geometry.py`, midpoint grid) before building.
- **Commit per milestone**, so a stop (usage limit, crash) keeps finished parts.
- **CHECK FIRST** in every brief: SolidWorks running and the MCP answering. It caught every infrastructure failure before any work was spent.

## Numbers

| Step | Wall clock | Turns | Tokens | Result |
|---|---|---|---|---|
| Spec (6 gate prompts + engine, 1 correction) | 8.5 min | — | worker 215 k context; 6 subagents ≈ 430 k | 6/6 gates pass; 5 part specs + assembly |
| Change turn (flywheel + fins, 1 correction) | 4 min | — | 1 resumed subagent ≈ 91 k | block v2, flywheel, assembly v2 |
| Parts | 38 min, including an MCP reconnect | 114 | worker 195 k context | 6/6 parts: bbox exact, volume within 0.5 mm³ |
| Assembly + GIF + README | 11 min | ≈ 35 (31 MCP calls) | worker 184 k context | 6 components, 11 mates, no interference, piston height to 0.001 mm |

- **Total:** ≈ 1 h of agent work; about 4.5 h elapsed, mostly waiting on a usage-window reset, a restarted SolidWorks and the user's answers.
- **Usage:** a Claude Pro 5-hour window went from 39 % to 88 % over the spec and parts steps.
- **Output:** 24 files, 730 lines of text: 8 specs, 4 verbatim chat turns, 6 parts, 1 assembly, the GIF (66 frames, 800 × 1000 px, 1.6 MB), `make_gif.py`, build notes, test run 2, README.

## What went wrong, and the fix

| Problem | Cost | Fix |
|---|---|---|
| The MCP server timed out on startup in two fresh sessions (default 30 s; the handshake takes ≈ 6 s but spikes under load) | Two runs stopped at CHECK FIRST; one needed a manual `/mcp` reconnect | Server installed as a tool (`uv tool install solidworks-mcp`) and `MCP_TIMEOUT=120000`. The next run connected first time |
| SolidWorks was closed between runs (twice) | Two stops at CHECK FIRST | The overseer checks for a running SolidWorks before starting a CAD run |
| The spec agent named one shared dimension four different ways, left out volumes, and wrote a delta without EXPECT | 2 correction messages | The rules are in SKILL.md v0.5 (findings 1, 2 and 10 in [test-run-2](../../docs/test-run-2.md#findings)) |
| The parts run took 114 turns against a 40-turn budget | Budget estimate only | Budget ≈ 20 turns per part through this MCP |
| Nine features could not be built literally (no mid-plane extrude, one loop per sketch, revolve only on the Front plane) | Workarounds, same solids; two parts have one extra feature | MCP limits, not spec errors; listed in [build-notes.md](build-notes.md) |

## Repeat it

1. Give a fresh agent only `skills/vibe-modelling-skill/SKILL.md` and your prompt. Answer its turn 1 as a user would, then say "send".
2. Lint every spec: `python skills/vibe-modelling-skill/scripts/lint_spec.py <file>`. Check that shared parameters have one name and one value everywhere.
3. With SolidWorks open and a SolidWorks MCP connected, have an agent build each part spec and compare each result with its EXPECT line.
4. Mate the parts per the assembly spec, check its EXPECT, then run `python skills/vibe-modelling-skill/scripts/make_gif.py <assembly spec>` (it reads DRIVER, EXPLODE, COLOURS and RENDER from the spec, [build-spec.md § Render](../../skills/vibe-modelling-skill/build-spec.md#render); this engine's GIF was made by its predecessor, before the spec carried them).
