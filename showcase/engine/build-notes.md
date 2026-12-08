# Engine build notes

SolidWorks 2020 via `solidworks-hjbaard` MCP 0.22.0. bbox in mm, volume in mm³.

| Part | bbox EXPECT → measured | volume EXPECT → measured | counts | result |
|---|---|---|---|---|
| wrist-pin v1 | 10 × 10 × 36 → 10 × 10 × 36 (Z -18..18) | 2827 → 2827.4 | 1 feature → 1 | pass |

## Deviations (spec not buildable literally)

1. All specs, "mid-plane" extrude: the MCP has no mid-plane option. Used a reference plane offset by -t/2, blind t toward +Z. Same solid.
2. All specs, "circle": the MCP sketch tool takes one outline of lines/arcs, so each circle is two semicircular arcs.
