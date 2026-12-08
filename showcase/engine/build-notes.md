# Engine build notes

SolidWorks 2020 via `solidworks-hjbaard` MCP 0.22.0. bbox in mm, volume in mm³.

| Part | bbox EXPECT → measured | volume EXPECT → measured | counts | result |
|---|---|---|---|---|
| wrist-pin v1 | 10 × 10 × 36 → 10 × 10 × 36 (Z -18..18) | 2827 → 2827.4 | 1 feature → 1 | pass |
| flywheel v1 | 70 × 70 × 10 (Z -10..0) → same | 29 311 → 29 311.1 | 5 holes → 5; 3 features → 4 (dev. 3) | pass |

## Deviations (spec not buildable literally)

1. All specs, "mid-plane" extrude: the MCP has no mid-plane option. Used a reference plane offset by -t/2, blind t toward +Z. Same solid.
2. All specs, "circle": the MCP sketch tool takes one outline of lines/arcs, so each circle is two semicircular arcs.
3. flywheel "Spoke holes" (one cut, 4 circles): one sketch cannot hold 4 circles through the MCP. Built as one Ø16 hole at (22,0) "Spoke holes" + circular pattern ×4: 4 features, not 3.
