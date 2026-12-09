<!-- Trial V2 (V1 + " Strict."). Fresh Opus subagent, first reply, verbatim. The agent hit a usage limit mid-reply and was resumed with "continue" before it answered. -->

**Part:** 5-cylinder radial engine, kinematic display model · an assembly of 9 custom parts (26 components) · machined · Mode: strict

I checked the piston motion with a quick simulation over 360° of crank rotation, using the values in the table below.

**Assembly**

| Field | Value | Status |
|---|---|---|
| What moves | The crankshaft turns. The master rod is driven by the crankpin and by piston 1. The 4 link rods hang off the master rod. The pistons slide in the cylinders. | Given / Resolved |
| Ground | Crankcase | Proposed |
| Orientation | Crank axis = model Y, with the prop end up (+Y). Cylinder 1 points front (+Z). Cylinders 2–5 follow every 72° in the rotation sense. | Proposed |
| Assembly origin | On the crank axis, in the plane of the cylinder axes (the crankcase origin) | Proposed |
| Interface dims | `crank_throw`=12 (stroke 24) · `crankpin_d`=10 · `journal_d`=10 · `master_len`=64 · `link_r`=15 · `link_len`=49 · `link_pin_d`=4 · `wrist_pin_d`=6 · `bore_d`=24 · `spigot_d`=30 · `cyl_seat_r`=48 · `cyl_pitch`=72° · `rod_t`=6 · `hub_t`=12 · `groove_w`=6.4 | Proposed |
| Fits | Crankpin and main journal: H7/g6 (running). Wrist pin floats, H7/g6 in both the piston and the rod eye. Link pin h6 pressed into the hub (P7) and running in the link eye (F7). Cylinder spigot in the crankcase: Ø30 H7/g6. Piston Ø23.95 in the Ø24 H7 bore. | Proposed |
| Driver | Crank angle. 0° = crankpin toward cylinder 1 (piston 1 at TDC). Positive = counterclockwise seen from the front (+Y). | Proposed |
| Explode (reverse of assembly order) | Rear cover −Y 60 → each cylinder 80 outward along its own axis → each piston 50 outward along its axis → wrist pins −Y 40 → link rods −Y 50 → link pins −Y 30 → master rod −Y 70 → crankshaft −Y 110 | Proposed |
| Fasteners | Holes are modelled but the screws are not: 4× M3 per cylinder and 5× M3 for the rear cover | Proposed |
| Units / tolerances | mm · ISO 2768-m | Proposed |

**Parts** (origin of each part in brackets)

| Part | Value | Status |
|---|---|---|
| **Crankcase** · 6061 [crank axis, cylinder plane] | Pentagonal block: 48 from the axis to each flat (one flat per cylinder), 48 deep (Y −24..24), 5 vertical corners R8. Cavity Ø80 from the rear face to Y 18, leaving a 6 mm front wall. Nose Ø30, Y 24..54. Main bore Ø10 H7 through the nose and front wall. Spigot bore Ø30 H7 through each flat, on the cylinder axis. 4× M3 tapped 6 deep per flat on PCD 36 at 45°. 5× M3 tapped 8 deep in the rear face at r 50, on the corner directions (36° + 72k). | Proposed |
| **Rear cover** · 6061 [axis, front face] | Same pentagon outline × 5 thick, corners R8. 5× Ø3.4 at r 50, matching the crankcase. Seated on the rear face (Y −29..−24). | Proposed |
| **Cylinder** ×5 · 6061 [own axis, flange seat face] | Spigot Ø30 g6, y −4..0 (reaches r 44 from the crank axis). Flange Ø46 × 4 with 4× Ø3.4 on PCD 36 at 45°. Barrel Ø30, y 4..52 (top at r 100). Bore Ø24 H7, blind from the spigot end to y 42, leaving a 10 mm head. 11 fins Ø44 × 1.5 at 4 pitch, first fin at y 8..9.5. Top edge C1. | Proposed |
| **Piston** ×5 · 6061 [pin axis] | Ø23.95 × 28. Crown is 12 above the pin, skirt 16 below. Rod slot 7 wide through the full diameter, from the skirt up to 8 above the pin (4 mm crown left). Pin bore Ø6 H7 across, parallel to Y. Crown edge C0.5. No ring grooves. | Proposed |
| **Wrist pin** ×5 · 1045 steel [axis, mid-length] | Ø6 g6 × 22, revolve | Proposed |
| **Crankshaft** · 1045 steel [main axis, web front face] | Web 8 thick (Y 6.5..14.5): an R30 counterweight arc opposite the pin, joined by tangent lines to an R10 boss at the crankpin. Crankpin Ø10 g6 at r 12, Y −6..6.5 (overhung). Journal Ø10 g6 from the web to Y 70. 1 mm D-flat on the last 12 mm, so you can see it turn. | Proposed |
| **Master rod** · 6061 [big-end axis, mid-plane] | Hub Ø40 × 12 with Ø10 H7 bore. Shank 8 wide × 6 thick, 64 from the big end to the small end. Small eye OD 11 with Ø6 H7. Groove 6.4 wide in the mid-plane, r 10..21, leaving a ±25° sector at the shank. 4× Ø4 P7 link-pin holes on r 15 at 72/144/216/288° from the shank. | Proposed |
| **Link rod** ×4 · 6061 [big-eye axis, mid-plane] | 49 between centres. Big eye OD 8 with Ø4 F7. Small eye OD 11 with Ø6 H7. Shank 5 wide, all 6 thick. | Proposed |
| **Link pin** ×4 · 1045 steel [axis, mid-length] | Ø4 h6 × 12, revolve | Proposed |
| Edges, other parts | None | Proposed |

**Assumptions:**
- I read "about 200 mm across" as the circle over the cylinder tips. It comes out at Ø202.
- I used real master-and-link-rod kinematics, sized so every piston reaches TDC at r 76 ±0.3. Results from the sweep:
  - Strokes are 24.00–24.05 mm.
  - The closest any crown gets to its head is 2.0 mm (cylinder 1).
  - Every skirt clears the master rod's big end (the hub) by at least 25.6 mm.
  - The steepest rod angle is 17°, and the rods still clear the bore by 1.3 mm.
- This is a kinematic model only: no valves, pushrods, spark plugs, intake or rings.
- The crankshaft runs in plain bores, with no bearings modelled.
- Steel is used for the crankshaft and pins, 6061 for everything else.

**Fixes:**
- The skill's explode directions are role or ±axis only. A cylinder or piston leaving along its own 72° axis fits neither, so I set those to "outward along own axis".
- Edge distance on the cylinder flange holes is 5 mm (1.47 × Ø), just under the 1.5 × Ø guideline for bolted holes. You can grow the flange to Ø48, which needs a 50-deep crankcase, or keep it as is.

**Alternatives:**
- **A (default):** master rod plus link rods, as above. This is how a real radial works.
- **B:** crank axis horizontal, as installed in an aircraft. Everything is the same except the explode reads front/back instead of up/down.
- **C:** cylinders built into the crankcase. That means 5 fewer parts, but the cylinders can't explode out.

**Note:** this is 9 custom parts and 26 components. They get built and checked one part at a time, each against its own expected size and volume, with the motion checked at 0/90/180/270°.

**Tip:** next time, say whether you want bearings, fasteners or the external valve gear (pushrods, rocker arms) included or left out.

Send now or change anything?
