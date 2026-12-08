# Engine build notes

SolidWorks 2020 via `solidworks-hjbaard` MCP 0.22.0. bbox in mm, volume in mm³.

| Part | bbox EXPECT → measured | volume EXPECT → measured | counts | result |
|---|---|---|---|---|
| wrist-pin v1 | 10 × 10 × 36 → 10 × 10 × 36 (Z -18..18) | 2827 → 2827.4 | 1 feature → 1 | pass |
| flywheel v1 | 70 × 70 × 10 (Z -10..0) → same | 29 311 → 29 311.1 | 5 holes → 5; 3 features → 4 (dev. 3) | geometry pass, feature count fail |
| crankshaft v1 | 56 × 56 × 40 (Z -35..5) → same | 22 995 → 22 994.9 | 2 features → 3 (dev. 4) | geometry pass, feature count fail |
| conrod v1 | 20 × 89 × 8 (Y -10..79) → same | 7446 → 7446.1 | 1 body, 2 holes, 5 features → same | pass |
| piston v1 | 39.8 × 32 × 39.8 (Y -16..16) → same | 17 981 → 17 981.4 | 1 body, boss gap 9, 4 features → same | pass |
| block v2 | 70 × 146 × 70 (Y -40..106, Z -35..35) → same | 133 698 → 133 697.9 | 1 body, 7 fins, 7 features → same | pass |

## Deviations (spec not buildable literally)

1. All specs, "mid-plane" extrude: the MCP has no mid-plane option. Used a reference plane offset by -t/2, blind t toward +Z. Same solid.
2. All specs, "circle": the MCP sketch tool takes one outline of lines/arcs, so each circle is two semicircular arcs.
3. flywheel "Spoke holes" (one cut, 4 circles): one sketch cannot hold 4 circles through the MCP. Built as one Ø16 hole at (22,0) "Spoke holes" + circular pattern ×4: 4 features, not 3.
4. crankshaft "Web and shaft" (revolve about Z, right plane): the MCP revolves only Front-plane profiles, so the axis cannot be Z. Built the same solid as two extrudes from Z=-12.5: "Web" Ø56 × 8 toward +Z, "Shaft" Ø12 × 22.5 toward -Z: 3 features, not 2.
5. conrod bores "through all, both directions": drilled from the +Z face, through all. Same solid.
6. piston "Pin bore" (front plane, through all both directions): the MCP sketch cut goes one way only. Sketched on a plane at Z=+25 (outside the part) and cut through all toward -Z. Same solid.
7. block "Fin" (extrude of a ring between two circles): one sketch cannot hold two loops through the MCP. Built "Fin" as a 360° revolve about Y of r 20..35, Y 52..54. Same solid, 1 feature.
8. block "Main bearing" (front plane, through all both directions): drilled from the back wall's +Z face (Z=-13), through all. Same solid.
9. Pattern features cannot be named through the MCP: "Fin pattern" is `LinearPattern`; the flywheel's is `CircularPattern`.

## About the spec files

No dimension was wrong, missing or ambiguous: all six volumes match to within 0.5 mm³. All deviations are MCP limits.
The sketch-to-model axis mapping is written in the block, flywheel and crankshaft specs only; the conrod, piston and wrist-pin specs rely on the mapping given in the skill's chat reply (`turn2.md`).

## Assembly

`engine-assembly-v2.SLDASM`, mates in spec order: `add_mate` for face mates (1, 2, 3, 7, 8, 11), win32com for the rest (4, 5, 6, 9, 10).

| Check | EXPECT | measured |
|---|---|---|
| components | 6 | 6, block fixed at the origin, 60 % transparent |
| mates | 11 | 11, no rebuild or mate errors |
| interference at 0/90/180/270° | none | none |
| piston origin Y at 0/90/180/270° | 90 / 67.08 / 50 / 67.08 | 90.000 / 67.082 / 50.000 / 67.082 |
| full turn, every 10° | no angle-mate flip | piston and crankpin on the slider-crank curve (±0.05), no flip |

Mates 7 and 8 did not over-define; the point-on-axis fallback was not used.

### Deviations from the assembly spec

1. Mates 4, 6 (origin point to plane), 9 (plane to plane angle) and 5, 10 (rotation lock): the MCP mates faces only and has no lock option. Made with `AddMate5`; same meaning.
2. DRIVER direction: the spec gives no sense of rotation. As built, a positive angle moves the crankpin toward +X (clockwise seen from the front).
3. EXPLODE "wrist-pin +Y 100 then +Z 40": two explode steps, end position as specified, but `make_gif.py` grows all steps together, so the "then" order is not shown.
