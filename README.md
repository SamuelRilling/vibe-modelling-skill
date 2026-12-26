# vibe-modelling-skill

An [Agent Skill](https://agentskills.io) that turns "make me a bracket for a motor" into a complete, buildable CAD design before anything is modeled. It proposes concrete values for what's missing, reports its assumptions, and asks "Send now or change anything?". With SolidWorks connected, one command then builds the parts, the mated assembly and a GIF of it moving.

**What it is for:** native SolidWorks files, with real features, real mates and sizes you can change afterwards. When you only want a 3D model to look at, print or share, Claude's own 3D Builds is the easier choice.

## Showcase

<img src="showcase/radial/build/radial5-engine-v2.gif" width="480" alt="5-cylinder radial engine in SolidWorks: the crankshaft turns twice and all five pistons follow, then the 11-step exploded view and back">

The prompt: "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads." Then one word: "Send".

Built in SolidWorks 2020: 12 part designs, 47 components, 104 mates, every EXPECT passed after one link-rod rebuild, and nothing typed after "Send". 239 min wall clock, 80 of them active and 125 waiting on the render; 63.5 M tokens over main session and 15 subagents, 96% of them cache reads. [How it was made, with every number and every deviation](showcase/radial/METHOD.md)

### An earlier, smaller one: a single-cylinder engine

<img src="showcase/engine/engine.gif" width="480" alt="Single-cylinder engine in SolidWorks: the crank turns, then the six parts explode apart and come back together">

The prompt: "model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts."

From the skill's first reply, all marked *Proposed*:

> - Bore Ø40, stroke 40 (crank radius 20), rod 70 centre to centre.
> - Block fixed; origin where the crank axis crosses the cylinder axis.
> - Overhung, one piece [crankshaft], so the rod slides on from the front.

One change turn added a flywheel and cooling fins. Each of the two turns needed one correction message to the specs. Built in SolidWorks 2020: 6 parts, volumes matched to within 0.5 mm³, 11 mates, no interference at 0/90/180/270°.

[Specs](showcase/engine/specs/) · [build notes and deviations](showcase/engine/build-notes.md) · [skill test run](docs/test-run-2.md)

## What it does

CAD programs build exactly what they are given. Natural-language requests leave most of a part undefined: "small hole", "thin plate", no origin, no material. The skill sits between the user and the CAD program and fixes that first.

- **Fewest exchanges with the CAD program.** Every exchange re-reads the whole conversation, so the skill decides everything first, sends it whole and answers only what failed. With SolidWorks, one command builds and checks the parts and the assembly.
- **Proposes instead of asking.** Every gap gets a value with a reason: "Holes → Ø4.5 mm (clearance for M4). OK?"
- **Three modes.** `default` proposes and reports what matters; `refine` asks every open choice as numbered questions, each with a proposal; `full` adds a menu of extras (GIF, STEP/STL, drawing PDF, design notes).
- **Checks the design.** Holes outside the part, pockets deeper than the plate, overlapping bolt circles, walls too thin for the process.
- **Reports assumptions** in plain sentences: "You didn't specify the plate thickness, so I went with 3 mm."
- **Builds it, or hands it over.** With SolidWorks: Python part files, `params.py` and an assembly text spec, built and checked by one command (`scripts/build.py`). For other CAD programs: a numbered plain-text feature list with parameters and an EXPECT block to check the result against.
- **Global variables.** Interface sizes are named once and become SolidWorks assembly global variables. Change one in the assembly's equations and every part made from it follows.
- **Keeps your edits.** A file you changed by hand in SolidWorks is left alone, never overwritten by a rebuild.
- **Same conventions every time**: up is the top-plane normal, the origin sits on the mating interface, and features are named by role, so later changes are edits.

## Install

| Install | What you do |
|---|---|
| **SolidWorks skill, any agent** (main) | copy the folder `skills/vibe-modelling-skill/` |
| **Claude Code plugin** | the two commands below |
| **General version, any CAD program** | copy two files, keeping their places: `SKILL.md` and `scripts/geometry.py` |

The SolidWorks build needs Windows, SolidWorks (tested on 2020), hjbaard's `solidworks-mcp` server on PATH, and [uv](https://docs.astral.sh/uv/), which fetches the scripts' Python packages. The build script starts the server itself, so your agent needs no MCP connector for it.

Where a copied folder goes (to update, copy it again):

| Agent | Where it goes |
|---|---|
| Claude Code | `~/.claude/skills/` (all your projects) or `<project>/.claude/skills/` (one project) |
| Claude app (claude.ai, desktop) | zip the folder and upload it in Settings, under Skills |
| Codex, Gemini CLI, Copilot and other [Agent Skills](https://agentskills.io) agents | their skills folder, or a project's `.agents/skills/` |

The plugin:

```
/plugin marketplace add SamuelRilling/vibe-modelling-skill
/plugin install vibe-modelling-skill@vibe-modelling
```

It contains the same skill folder, and its skill name gets a prefix (`vibe-modelling-skill:vibe-modelling-skill`). Update it with `claude plugin marketplace update vibe-modelling`, then `claude plugin update vibe-modelling-skill@vibe-modelling`. Don't also copy the folder into Claude Code, or the skill loads twice.

### Without SolidWorks

- **No CAD connection:** you get the feature list in the chat after you send. Build it by hand, or paste it into an agent that is connected to CAD.
- **Another CAD program with an MCP server:** the agent builds the feature list with that server's tools and compares the result with its EXPECT line. The list names planes by role (top / front / right) and never uses one program's API. If the server lacks an operation, the agent should say so instead of improvising.

## Example

> **You:** a plate to mount a NEMA 17 motor, aluminum
>
> **Skill:** proposes a 60 × 60 × 5 mm plate, the NEMA 17 bolt pattern (31 mm, M3 clearance Ø3.4), a Ø22.5 pilot bore, the origin on the bore axis at the mounting face, then lists its assumptions and ends with "Send now or change anything?"

## How it decides

- **A part is fully defined** when its interfaces, envelope, datum and process are known, and every feature has four slots filled: what, size, where, how far.
- **Least information wins**: a standard name ("M5", "608") beats a relation ("centered", "8 mm from the edge"), which beats a raw number.
- **Questions are aimed by leverage**: interfaces first (one answer fixes many dimensions), finishing details last.
- **The handoff is structured, not prose.** Prose is ambiguous. The portable form is a text feature list, because code ties a spec to one CAD program. With SolidWorks connected, parts are Python files instead, so one script builds them without an exchange per feature.
- **Math is deterministic where it can be.** `scripts/geometry.py` checks bolt circles, edge distances and walls and computes bbox and volume for EXPECT, matched against SolidWorks measurements in the tests. `build.py` checks every call and every line before it builds anything.

## Docs

- [SKILL.md](skills/vibe-modelling-skill/SKILL.md): the skill itself.
- [solidworks.md](skills/vibe-modelling-skill/solidworks.md): part files, the assembly spec and the build, for SolidWorks.
- [example/](skills/vibe-modelling-skill/example/): a complete worked example, a hinge.
- [docs/conventions.md](docs/conventions.md): the orientation, origin and iteration rules, and why.
- [docs/prompt-research.md](docs/prompt-research.md): research on what makes a good CAD prompt and handoff format.
- [docs/test-run-1.md](docs/test-run-1.md): gate tests on 5 prompts and two parts built in SolidWorks.
- [showcase/radial/PROMPT.md](showcase/radial/PROMPT.md): how to write a prompt for this skill, taken apart on a radial-engine showcase, with trial evidence.

## Status

v0.14, early. Tested on prismatic and turned parts, engines, a hinge and a crank-slider in SolidWorks 2020. Drawings: full mode can add a PDF per part (front, top, right and isometric views; dimensions not guaranteed). Freeform shapes are out of scope.

Run the tests (Windows with uv and `solidworks-mcp`, SolidWorks not needed; none is skipped):

```
uv run --with pytest --with pywin32 --with pillow --with "mcp>=1.2,<2" --with jsonschema pytest tests
```

Before a release, build the four bench models in a running SolidWorks, about 30 minutes; name one (`hinge`) to build only that:

```
uv run tests/bench/bench.py
```

MIT licensed.
