# vibe-modelling-skill

A Claude skill that turns "make me a bracket for a motor" into a complete, buildable CAD spec before anything is modeled. It proposes concrete values for what's missing, reports its assumptions, and asks "Send now or change anything?".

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
- **Hands off a build spec.** With SolidWorks: Python part files, `params.py` and an assembly text spec, built and checked by one command (`scripts/build.py`). For other CAD programs: a numbered plain-text feature list with parameters and an EXPECT block to check the result against.
- **Global variables.** Interface sizes are named once and become SolidWorks assembly global variables. Change one in the assembly's equations and every part made from it follows.
- **Keeps your edits.** A file you changed by hand in SolidWorks is left alone, never overwritten by a rebuild.
- **Same conventions every time**: up is the top-plane normal, the origin sits on the mating interface, and changes after a build go out as a delta.

## Install

| Install | What you do |
|---|---|
| **SolidWorks skill, any agent** (main) | copy the folder `skills/vibe-modelling-skill/`; needs hjbaard's `solidworks-mcp` server |
| **Claude Code plugin** | the two commands below |
| **General version, no SolidWorks** | copy the same folder without `solidworks.md`, `scripts/make_gif.py`, `build.py`, `assembly.py`, `mates.py` and `saved.py` |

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

### With or without a CAD connection

The skill turns your request into a **build spec**. Whatever is connected to your agent does the building; for SolidWorks the skill ships the script that does it.

- **Skill only, no CAD connection:** you get the spec in the chat after you send. Build it by hand from the list, or paste it into an agent that is connected to CAD.
- **With a CAD MCP server** (a connector that lets the agent drive a CAD program): after you send, the agent builds the spec using that server's tools, then compares the result with the spec's EXPECT line (size, hole count, volume) if the server can measure it. With SolidWorks, the skill's `build.py` starts hjbaard's `solidworks-mcp` itself, so the agent needs no MCP connector for the build or the GIF.
- **Another CAD program, another MCP server:** the skill works the same, because the spec names planes by role (top / front / right) and never uses one program's API or axis letters. The agent translates the spec into whichever server's tools it has. What changes is how much that server can do: if it's missing an operation (a revolve, a chamfer), the agent should say so instead of improvising.

Requirements for the build script and the GIF render: SolidWorks, the solidworks-mcp server, and uv (it fetches the scripts' Python packages).

The skill doesn't include an MCP server; install one for your CAD program separately. Tested with hjbaard's `solidworks-mcp` on SolidWorks 2020, and earlier with [sw_mcp](https://github.com/tylerstoltz/sw_mcp). Writing a server or builder? See [build-spec.md](skills/vibe-modelling-skill/build-spec.md#for-builder-authors).

## Example

> **You:** a plate to mount a NEMA 17 motor, aluminum
>
> **Skill:** proposes a 60 × 60 × 5 mm plate, the NEMA 17 bolt pattern (31 mm, M3 clearance Ø3.4), a Ø22.5 pilot bore, the origin on the bore axis at the mounting face, then lists its assumptions and ends with "Send now or change anything?"

## How it decides

- **A part is fully defined** when its interfaces, envelope, datum and process are known, and every feature has four slots filled: what, size, where, how far.
- **Least information wins**: a standard name ("M5", "608") beats a relation ("centered", "8 mm from the edge"), which beats a raw number.
- **Questions are aimed by leverage**: interfaces first (one answer fixes many dimensions), finishing details last.
- **The handoff is structured, not prose.** Prose is ambiguous. The portable form is a text feature list, because code ties a spec to one CAD program. With SolidWorks connected, parts are Python files instead, so one script builds them without an exchange per feature.
- **Math is deterministic where it can be.** `scripts/geometry.py` checks bolt circles, edge distances and walls and computes bbox and volume for EXPECT; `scripts/lint_spec.py` checks a spec against the format. Both are matched against SolidWorks measurements in the tests.

## Docs

- [SKILL.md](skills/vibe-modelling-skill/SKILL.md): the skill itself.
- [build-spec.md](skills/vibe-modelling-skill/build-spec.md): the build spec format, for anyone writing a builder.
- [examples/](examples/): complete specs and a delta spec.
- [docs/conventions.md](docs/conventions.md): the orientation, origin and iteration rules, and why.
- [docs/prompt-research.md](docs/prompt-research.md): research on what makes a good CAD prompt and handoff format.
- [docs/test-run-1.md](docs/test-run-1.md): gate tests on 5 prompts and two parts built in SolidWorks.
- [showcase/radial/PROMPT.md](showcase/radial/PROMPT.md): how to write a prompt for this skill, taken apart on a radial-engine showcase, with trial evidence.

## Status

v0.11, early. Tested on prismatic and turned parts and engine assemblies in SolidWorks 2020. Assemblies are in scope. Drawings: full mode can add a PDF per part (front, top, right and isometric views; dimensions not guaranteed). Freeform shapes are out of scope.

Run the tests with `uv run --with pytest pytest tests`. MIT licensed.
