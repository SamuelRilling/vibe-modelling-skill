# Engine build notes

SolidWorks 2020 via `solidworks-hjbaard` MCP 0.22.0. bbox in mm, volume in mm³.

| Part | bbox EXPECT → measured | volume EXPECT → measured | counts | result |
|---|---|---|---|---|
| wrist-pin v1 | 10 × 10 × 36 → 10 × 10 × 36 (Z -18..18) | 2827 → 2827.4 | 1 feature → 1 | pass |
| flywheel v1 | 70 × 70 × 10 (Z -10..0) → same | 29 311 → 29 311.1 | 5 holes → 5; 3 features → 4 (dev. 3) | pass |
| crankshaft v1 | 56 × 56 × 40 (Z -35..5) → same | 22 995 → 22 994.9 | 2 features → 3 (dev. 4) | pass |
| conrod v1 | 20 × 89 × 8 (Y -10..79) → same | 7446 → 7446.1 | 1 body, 2 holes, 5 features → same | pass |
| piston v1 | 39.8 × 32 × 39.8 (Y -16..16) → same | 17 981 → 17 981.4 | 1 body, boss gap 9, 4 features → same | pass |

## Deviations (spec not buildable literally)

1. All specs, "mid-plane" extrude: the MCP has no mid-plane option. Used a reference plane offset by -t/2, blind t toward +Z. Same solid.
2. All specs, "circle": the MCP sketch tool takes one outline of lines/arcs, so each circle is two semicircular arcs.
3. flywheel "Spoke holes" (one cut, 4 circles): one sketch cannot hold 4 circles through the MCP. Built as one Ø16 hole at (22,0) "Spoke holes" + circular pattern ×4: 4 features, not 3.
4. crankshaft "Web and shaft" (revolve about Z, right plane): the MCP revolves only Front-plane profiles, so the axis cannot be Z. Built the same solid as two extrudes from Z=-12.5: "Web" Ø56 × 8 toward +Z, "Shaft" Ø12 × 22.5 toward -Z: 3 features, not 2.
5. conrod bores "through all, both directions": drilled from the +Z face, through all. Same solid.
6. piston "Pin bore" (front plane, through all both directions): the MCP sketch cut goes one way only. Sketched on a plane at Z=+25 (outside the part) and cut through all toward -Z. Same solid.
