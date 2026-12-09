# Test run 3 — SKILL.md v0.5

Date: 2026-12-08. One fresh Sonnet agent. It read a copy of `SKILL.md` (its one permitted file read; the text was not pasted into its prompt), was told it had no tools after that, and got one prompt, then "send". No hints, no correction. The user's global agent instructions were also in its context. No CAD build.

Prompt: "model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts."

Output: turn 1 ending with "Send now or change anything?", then 5 part specs and 1 assembly spec.

| Check | Result |
|---|---|
| `lint_spec.py` errors | Pass: 0 errors in 6 specs; 4 warnings, all false (finding 1) |
| One name and value per shared parameter | Pass: `cyl_bore_d`, `main_d`, `crankpin_d`, `wristpin_d`, `crank_r`, `rod_t` identical wherever used |
| Volume and absolute bbox in every part EXPECT | Pass: 5 of 5; volumes agree with a separate hand calculation |
| Assembly spec matches the template | Pass: the seven lines in order, 5 instances, 11 mates with DRIVER, 0° and sense stated, one direction per explode step, piston origin at 0/90/180/270° |
| Axis mapping inside each spec | Pass |
| Values unchanged after "send" | Pass |
| Wrist pin revolved | Pass |

SKILL.md was not revised and the agent was not rerun.

## New findings

Not fixed in this run.

1. **Lint reports used parameters as unused** when they follow a range (`x 0..piston_d/2`): the check treats the second dot as a member access. → `lint_spec.py`.
2. **Not verified:** whether the 11 mates over-define the assembly, and whether the geometry is free of interference. Both need a CAD build.

## CAD build

Specs recovered verbatim into `docs/test-run-3/specs/` (one file per fenced block of the agent's reply; trailing newline added). Built part by part in SolidWorks 2020 (Spanish) through `solidworks-hjbaard` MCP 0.22.0; saved as `docs/test-run-3/engine-<part>-v1.SLDPRT` (the spec's `file` names). Volumes in mm³. "Features" = modelling features, planes and sketches not counted.

| Part | bbox EXPECT → measured | volume EXPECT → measured | counts EXPECT → measured | result |
|---|---|---|---|---|
| frame | 70 × 157 × 50 (X ±35, Y -45..112, Z -34..16) → same | 136401.7 → 136401.6 | 1 hole → 1; 4 features → 4; 1 body → 1 | pass |
| crankshaft | 56 × 56 × 47 (Z -42..5) → same | 42914.2 → 42914.2 | 0 holes → 0; 3 features → 3; 1 body → 1 | pass |
| connecting-rod | 20 × 88 × 8 (Y -10..78, Z ±4) → same | 6827.9 → 6827.9 | 2 holes → 2; 5 features → 5; 1 body → 1 | pass |
| piston | 39.9 × 36 × 39.9 (Y -16..20) → same | 35409.5 → 35409.9 | 1 hole (through both sides) → 1 feature, 2 cylinder faces; 3 features → 3; 1 body → 1 | pass (volume +0.4, 1e-5 relative: the spec's hand value is that much off) |
| wrist-pin | 10 × 10 × 34 (Z ±17) → same | 2670.4 → 2670.4 | 0 holes → 0; 1 feature → 1; 1 body → 1 | pass |

No dimension was wrong, missing or ambiguous in the five part specs. Every shared interface value agreed between specs.

### Deviations (MCP limits)

1. "circle" in every sketch: the MCP takes one outline of lines/arcs, so each circle is two semicircular arcs (extrude_sketch / cut_sketch). Same solid.
2. "start offset Z/Y = …" everywhere: built on a reference plane at that offset. Same solid.
3. wrist-pin "revolve 360° about the Z axis": the MCP revolves only profiles in the Front plane about an axis in it, so Z is not possible. Built as a Ø10 extrude of 34 from Z = -17. Same solid, still 1 feature.
4. piston "revolve", connecting-rod bores "through all toward -Z", piston "through all toward +Z" pin hole: as specified (hole from the +Z face; cut_sketch with reverse from a plane at Z = -20).
5. Feature build order in connecting-rod: Shank was extruded before Big end and Small end; the solid and feature count are the same.
6. Hole features (frame, connecting-rod): add_hole_on_face; feature names are the spec's.

### Findings (spec)

1. Assembly spec: `EXPECT: 5 components · 11 mates` but the MATES block lists 10 lines (concentric/distance/…, last is `pin.top plane parallel piston.top plane`). Count mismatch inside the spec; the assembly run must decide which is meant.
2. Piston EXPECT volume 35409.5 is 0.4 mm³ below the CAD value 35409.9 (pin hole through the slot walls); a hand-calculation rounding, not a geometry error.
