# Test run 2 — SKILL.md v0.4

Date: 2026-12-08. Row 7 continues agent 6. Method: 6 fresh Sonnet agents, each given only the text of `SKILL.md`, a line saying it has no tools, and one user prompt; each produced the turn-1 reply and, after "send", the build spec. No agent used a tool. The user's global agent instructions (response style, coding rules) were also in each agent's context, so this is not a perfectly clean room. No CAD build.

Prompts 3, 4 and 5 are summaries in [test-run-1](test-run-1.md), so they were rewritten; the text in the table is exactly what was sent.

| # | Prompt (type) | Result | Notes |
|---|---|---|---|
| 1 | "make me a small bracket to hold a motor" (vague) | Pass | NEMA 17 L-bracket from memory (marked), 3 alternatives, tip. Caught its own screw-head/motor clash and offered 2 fixes, but the table above still showed the old height. Spec lint clean; 9 holes, 6 features and volume 22 770 mm³ check out. |
| 2 | "draft mode: a box with a lid for an arduino uno, 3d printed" (vague, draft) | Pass, with errors in turn 1 | Uno data marked from memory, USB overhang stated. After "send" it corrected three turn-1 claims (board goes in tilted; lid closes the slots; headroom). Gave 2 part specs + assembly spec; lint: 0 errors, 1 warning (unused `lip_t`). Draft reply ran to 12 bullets. |
| 3 | "model a 50 × 30 × 3 mm steel plate with M6 holes on a Ø60 bolt circle, a Ø25 center hole and a 40 × 20 × 5 mm pocket" (conflicting) | Pass, spec fails lint | Caught all three conflicts, offered 3 plate options and 2 pocket options, kept the user's thickness. Counts and volume 6862 mm³ correct. Lint: 2 errors, `cos` and `sin` in PARAMETERS read as undefined names. |
| 4 | "model a brass flanged bushing: 8 mm H7 bore, 12 mm body OD, 24 mm flange 4 mm thick, 20 mm overall length, 0.5 mm × 45° chamfers on the outer edges" (complete) | Pass | Clean table, wall check, one revolve, lint clean, volume 2591 mm³ matches the v0.1 build (2590.6). |
| 5 | "strict mode: a 6061 aluminum motor plate, 6 mm thick, with a 7 mm deep seat for a 608 bearing" (conflicting, strict) | Pass | Caught the seat/plate conflict, kept both values with a 4 mm boss, offered 2 other fixes. Invented a belt-drive layout (120 × 60, slots) and said so. Lint clean; 9 features correct; no volume. |
| 6 | "model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts." (assembly) | Pass after one correction | 5 parts + assembly spec. First specs linted without errors but named shared dimensions differently and 3 parts had no volume. Files: [turn 1](../showcase/engine/turn1.md), [reply after correction](../showcase/engine/turn2.md), [specs](../showcase/engine/specs/). |
| 7 | "Change: add a flywheel (your alternative 2) and cooling fins on the cylinder." (change turn, same agent as 6) | Pass after one correction | Showed only changed rows, listed unchanged parts, raised one new conflict (fins hide the piston) with 2 options, ended with "Send now or change anything?" (*Workflow* step 8). Values held after "send". Gave a delta spec plus complete block v2, flywheel and assembly v2 specs; the delta had no EXPECT line until asked. Files: [change reply](../showcase/engine/turn3.md), [specs reply](../showcase/engine/turn4.md). |

**Criteria met in all 6:** ended turn 1 with "Send now or change anything?"; no bare questions; assumptions stated in plain sentences; build specs used the four slots, named parameters and EXPECT; feature and hole counts in EXPECT correct (counted from the spec, not built).

## The five v0.2 fixes

| Fix | Shown? |
|---|---|
| 1. Smallest change + ≥ 2 options | Yes: 1 (its own clash), 3, 5. In 3 the default 70 × 45 is close to, not exactly, the smallest plate. Not triggered in 2, 4, 6. |
| 2. Sketch coordinates + axis mapping | Yes: 1–5. Partly in 6: the mapping is stated outside the spec blocks, so the saved spec files don't carry it. |
| 3. Turned parts as one revolve | Yes: 4; crankshaft and piston in 6. **No** for the wrist pin in 6 (circle extrude). |
| 4. From memory + keep-outs | Yes: 1 (motor, shaft, pilot), 2 (board, USB overhang), 5 (motor). Not triggered in 3, 4, 6. |
| 5. Feature-vs-feature interference | Yes: 3 (bore splits the pocket), 1 (screw heads vs motor); 6 hand-checked moving clearances. |

## Findings

Not fixed in this run; the marks name the v0.5 `SKILL.md` section that fixes each.

1. **Shared parameter names were not shared** (6): `pin_d` / `bore` / `pin_bore` / `d` for two diameters; `main_d` vs `shaft_d`. One correction message fixed it. → *Checklist › Assembly*, *Conventions › Interfaces between parts*. **Fixed in v0.5** (SKILL.md › Checklist › Assembly).
2. **No volume in EXPECT** (2, 5, and 3 of 5 engine parts at first). The skill never asks for it. → *Build spec › Rules*. **Fixed in v0.5** (SKILL.md › Build spec › Rules).
3. **Lint rejects trig functions** the skill naturally writes for bolt circles (3). → *Build spec › Rules* (or `lint_spec.py`). **Fixed in v0.5** (`lint_spec.py`; no SKILL.md change).
4. **Turn-1 values changed after "send"** (2: three claims; 6: block depth 48 → 50), although "send" is meant to be final. Related: 1 left old values in the table after choosing a default fix. → *Modes*, *Workflow* steps 4 and 8. **Fixed in v0.5** (SKILL.md › Modes; Workflow step 7).
5. **Axis mapping outside the spec** (6). A builder given only the spec files lacks it. → *Build spec › Rules*. **Fixed in v0.5** (SKILL.md › Build spec › Rules).
6. **Assembly spec format drifts** from [build-spec.md](../skills/vibe-modelling-skill/build-spec.md#assembly-spec) (2, 6): one-line COMPONENTS without instance names, `+Y` instead of up/front in EXPLODE, extra lines (START POSITIONS, APPEARANCE), driver listed under MATES and again under DRIVER, a two-move explode step; 2 has no units or file. Lint passes them anyway. → *Checklist › Assembly* names the lines but shows no template. **Fixed in v0.5** (SKILL.md › Build spec › assembly template).
7. **Wrist pin not revolved** (6). → *Design intent*. **Fixed in v0.5** (SKILL.md › Design intent).
8. **Unused parameters** in the first engine specs (10 warnings) and the Uno lid; the correction round removed the engine's. → *Build spec › Rules* (the skill doesn't say every parameter must be used). **Fixed in v0.5** (SKILL.md › Build spec › Rules).
9. **Draft mode is not short** (2). → *Output format*. **Fixed in v0.5** (SKILL.md › Output format).
10. **Delta spec without EXPECT** (7), although the skill's template has one. → *Build spec* (delta spec). **Fixed in v0.5** (SKILL.md › Conventions › Change tracking).
11. **No delta format for assemblies** (7): the agent wrote one `DELTA` for the whole assembly, covering a new part, new features and new mates; adding a feature was labelled `edit`, which the skill defines as changing a value. → *Conventions › Change tracking*. **Fixed in v0.5** (SKILL.md › Conventions › Change tracking).
12. **Unused shared parameters** (7): the flywheel declares `wall_zr` and `fly_gap`, which only the assembly uses (2 lint warnings). → *Conventions › Interfaces between parts*. **Fixed in v0.5** (SKILL.md › Conventions › Interfaces between parts).

In 7, findings 6 (assembly format) persists; finding 5 (axis mapping) is fixed in the block and flywheel specs but not in the four unchanged parts.

**To watch in the build** (6, 7): the subagent warns that mates 7 and 8 may over-define, with a fallback in its builder notes.

## Volume checks (engine)

| Part | Spec | Independent | Method |
|---|---|---|---|
| Wrist pin | 2827 | 2827.4 | `geometry.py revolve` |
| Crankshaft | 22 995 | 22 994.9 | `geometry.py revolve` + crankpin cylinder |
| Piston | 17 981 | 17 985 | midpoint grid |
| Connecting rod | 7446 | 7446 | midpoint grid |
| Block v1 | 107 309 | 107 256 | midpoint grid |

| Block v2 (finned) | 133 698 | 133 656 | midpoint grid |
| Flywheel | 29 311 | 29 311.0 | `geometry.py revolve` disc − 4 hole cylinders |

All within 0.5 %.
