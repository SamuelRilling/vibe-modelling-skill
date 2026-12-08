> model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts.

**Part:** single-cylinder engine, animation model · assembly of 5 custom parts (block, crankshaft, connecting rod, wrist pin, piston) · machined · Mode: normal

Axes: Y is up (cylinder axis), Z is the crank axis (front = +Z). Units are mm.

| Field | Value | Status |
|---|---|---|
| Motion | Crank turns, rod swings, piston slides; one angle drives it, 0° = top dead centre | Given / Proposed |
| Ground and origin | Block fixed; origin where the crank axis crosses the cylinder axis | Proposed |
| Core sizes | Bore Ø40, stroke 40 (crank radius 20), rod 70 centre to centre | Proposed |
| **Block** (6061) | One piece, 60 W × 146 H × 48 D | Proposed |
| · Foot | 60 × 48 × 6, top face 34 below the crank axis | Proposed |
| · Back wall | 60 W × 10 thick, from the foot to 46 above the crank axis; front face 13 behind the centre plane | Proposed |
| · Cylinder | OD 50, from 40 to 106 above the crank axis, open top | Proposed |
| · Bore | Ø40, from the top down to 30 above the crank axis (relieves the back wall for the piston) | Proposed |
| · Main bearing | Ø12 H7 through the back wall, on the crank axis | Proposed |
| **Crankshaft** (steel 1045) | Overhung, one piece, so the rod slides on from the front | Proposed |
| · Web disc | Ø56 × 8, 0.5 in front of the back wall | Proposed |
| · Main shaft | Ø12 g6 × 22.5, rearward from the disc (12 sticks out behind the block) | Proposed |
| · Crankpin | Ø10 g6 × 9.5, forward from the disc, 20 off axis | Proposed |
| **Connecting rod** (6061) | 8 thick, shank 10 wide, centred on the cylinder axis | Proposed |
| · Big end | OD 20, bore Ø10 H7 | Proposed |
| · Small end | OD 18, bore Ø10 H7 | Proposed |
| **Wrist pin** (steel) | Ø10 g6 × 36, solid | Proposed |
| **Piston** (6061) | Ø39.8 × 32 (0.1 gap per side), pin axis 16 below the crown | Proposed |
| · Hollow | Open bottom, wall 3, crown 5 | Proposed |
| · Pin bosses | 2 × Ø16, 9 gap between them for the rod | Proposed |
| · Pin bore | Ø10 H7 through | Proposed |

**Hand-checked clearances** (not yet verified in CAD):
- Piston crown travels from 106 (flush with the cylinder top) to 66 above the crank axis.
- The lowest point of the skirt clears the crank disc by 6.
- The big end clears the foot by 4.
- The rod swings up to ±16.6° and clears the piston skirt and cylinder.

**Assumptions:**
- "Main parts" means no head, valves, camshaft, rings, bearings, fasteners or mounting holes.
- It is a visual and kinematic model, not a working engine.
- The block is shown semi-transparent so you can see the piston move.
- The mates hold the rod and wrist pin in place, so there are no clips or retainers.
- "Animate" means you can drag the crank or step the driving angle. A saved video or motor study is not included.

**Alternatives:**
1. **Bare mechanism (default):** the five parts above.
2. **Add a flywheel:** one more part on the rear shaft. It makes the rotation easier to see.
3. **3D-printable version:** looser fits (0.25–0.40 per side on moving joints) and retainers for the pins. It needs more design work.

**Tip:** next time, give the bore, stroke and whether you will print it; those set most of the other sizes.

Send now or change anything?
