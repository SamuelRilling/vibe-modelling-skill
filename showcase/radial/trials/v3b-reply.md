<!-- Trial V3b (re-roll of V3, same prompt, new fresh Opus subagent). First reply, verbatim. -->

I've written the strict-mode spec below. Nothing has been modelled yet; that waits until you send.

**Part:** 5-cylinder radial engine · assembly of 11 custom parts (42 components) · machined display model · Mode: strict

| Field | Value | Status |
|---|---|---|
| Units / envelope | mm · about 203 (X) × 193 (Y) × 79 (Z), Ø204 measured over the head-cap corners | Given (~200) / Proposed |
| Function | Display piece that animates and explodes: the crank turns, a master rod and 4 link rods drive the 5 pistons | Given / Resolved |
| Kinematics | Master rod plus articulated link rods; all cylinders in one plane | Proposed (see Alternatives) |
| Bore × stroke | 22 × 24 (`crank_r` 12) · `rod_L` 60 · `link_L` 44 · `knuckle_r` 16 | Proposed |
| Assembly frame | Origin on the crank axis, in the plane of the cylinders. +Y up (cylinder 1), +Z front (prop end), +X right seen from the front | Proposed |
| Cylinder layout | 5 cylinders at 72°, cylinder 1 at +Y, numbered clockwise seen from the rear (the direction of rotation). The master rod is in cylinder 1 | Proposed |
| Material | 6061-T6: crankcase, rear cover, cylinders, heads, pistons, pushrod tubes · 4140 steel: crankshaft, rods, pins | Proposed |
| Process | Machined (nominal sizes; display only) | Default |
| Part frames | Crankcase and rods: sketched on the front plane and extruded along the crank axis, so each part's frame matches the assembly frame. Turned parts (crankshaft, cylinders, heads, pistons, pins, tubes, cover): axis vertical along part Y | Proposed |
| Interfaces | `crankpin_d` 12 · `journal_d` 12 · `knuckle_d` 4 · `wristpin_d` 6 · `bore_d` 22 · `seat_d` 26 · `seat_r` 48 (seat flat to crank axis) · `deck_r` 83 (top of cylinder) · `tube_d` 6 at tangential ±7, Z 28, from ρ40 to ρ97 | Proposed |
| **crankcase** | Pentagon prism with its flats at `seat_r` 48 (one flat facing +Y), Z −22 to +24, corners R8 · cavity Ø80 cut from the rear face, 40 deep (leaves a 6 mm front wall) · nose boss Ø30 × 20 on the front face · nose bore Ø12 H7, through · cylinder seat Ø26 H7, from each flat into the cavity on the cylinder axis at Z 0 (1 seat + pattern 5×) · tappet boss on the front face for each cylinder: 24 wide × ρ36–46 × Z 24–33, with 2 tube sockets Ø6 × 6 deep, radial from its outer face, at ±7, Z 28 (pattern 5×) | Proposed |
| **crankshaft** | Origin on the main axis at mid-length of the crankpin; +Y = front · web 6 thick (Y 8–14), pear-shaped: R20 arc on the main axis + R10 arc on the crankpin, joined by tangent lines · crankpin Ø12 g6, Y −7 to 8, offset 12 along +X · main journal Ø12 g6, Y 14 to 52 | Proposed |
| **master-rod** | Origin on the crankpin bore axis, symmetric about Z 0 · big end Ø42 × 12 · 6 mm gap for the link rods (annulus Ø42/Ø20 between Z −3 and +3) leaves a Ø20 hub and two 3 mm flanges · crankpin bore Ø12 H7 · shank 6 thick, tapering from 8 to 6 wide · small end Ø11 × 6 at 60, bore Ø6 F7 · 4 knuckle-pin holes Ø4 H7 on r16 at 72/144/216/288° from the shank | Proposed |
| **link-rod** ×4 | Origin on the knuckle-eye axis, symmetric about Z 0, 5.6 thick · knuckle eye Ø9, bore Ø4 F7 · shank 5 wide · small eye Ø10 at 44, bore Ø6 F7 | Proposed |
| **piston** ×5 | Revolve; origin on the wrist-pin axis · Ø22 f7 × 20 (Y −11 to +9), crown 3 thick · bore inside the skirt Ø18, 17 deep from the bottom · 2 ring grooves 1 wide × 1 deep, at Y 6.5–7.5 and 4.5–5.5 · pin bore Ø6 H7 through along Z at Y 0 | Proposed |
| **wrist-pin** ×5 / **knuckle-pin** ×4 | Ø6 h6 × 20 / Ø4 m6 × 12 | Proposed |
| **cylinder** ×5 | Revolve; origin on the bore axis at the flange's bottom face (on the crankcase flat at ρ48) · spigot Ø26 g6 × 8 below the flange (ρ40–48) · flange Ø44 × 4 · barrel Ø28 with **6 fins Ø44 × 1.5 at 3.5 pitch**, the first at Y 8 · top flange Ø36 × 5, ending at Y 35 (`deck_r` 83) · bore Ø22 H7, through | Proposed |
| **head** ×5 | Revolve; origin on the axis at the bottom face (ρ83) · base Ø36 × 3 · core Ø30 · **3 fins Ø48 × 1.5** at Y 4.5 / 8 / 11.5 · cap Ø40 up to Y 17 (ρ100) · 2 rocker boxes at X 2–12, Y 9–17, Z 14–32, each with a tube socket Ø6 × 5 up from its bottom face at X ±7, Z 28 (one box mirrored about the right plane) | Proposed |
| **pushrod-tube** ×10 | Revolve; origin at the bottom end · Ø6 h9 with Ø4 bore × 57, parallel to the cylinder axis · 2 tube nuts Ø8 × 3 at Y 6–9 and 49–52, which sit against the boss and the rocker box | Proposed |
| **rear-cover** | Revolve; origin on the axis at its front (mating) face · disc Ø92 × 5 plus a locating spigot Ø80 g6 × 3 into the cavity | Proposed |
| Bolt heads (display only) | M3 socket-head look: Ø5.5 × 3 with a 2.5 AF hex socket 1.5 deep · 4 per cylinder flange on BCD 35 at 45° · 4 per head cap on BCD 30 at 45° · 6 on the rear cover on BCD 86, first one at the top. They are features of the part they sit on, with no holes under them | Proposed |
| Edge treatment | **Crankcase:** front and rear outer edges C1, nose-boss root R2, tappet-boss edges R1 · **Crankshaft:** journal and crankpin roots R1, journal end C1, crankpin end C0.5, web edges C0.5 · **Master rod:** shank-to-hub and shank-to-eye R2, flange outer edges C0.5 · **Link rod:** shank-to-eye R1.5 · **Cylinder:** flange outer edge C0.5, spigot lead-in C0.5 · **Head:** cap top edge R1, rocker-box outer edges R1.5 · **Piston:** crown edge C0.5 · **Pins:** ends C0.5 (wrist) / C0.3 (knuckle) · **Rear cover:** outer edge C1 · **Bolt heads:** top edge C0.3 | Proposed |
| Tolerances | ISO 2768-m generally, plus the named fits in the rows above; everything modelled at nominal | Proposed |
| Ground / motion | Crankcase is ground. Driver: crankshaft angle to the crankcase, 0° = cylinder 1 at TDC, positive = clockwise seen from the rear. Rods, pistons and pins follow; all other parts are fixed | Proposed |
| Explode (reverse of assembly) | 1. Heads 70 outward along their own cylinder axes · 2. Tubes 35 outward · 3. Cylinders 50 outward (clears the pistons) · 4. Rear cover 120 back · 5. Wrist pins 30 front · 6. Pistons 30 outward · 7. Link rods 20 outward · 8. Knuckle pins 60 back · 9. Master rod 35 back · 10. Crankshaft 90 back (the web is too big to exit through the front) | Proposed |

**Assumptions:**
- "Finned cylinders" means turned ring fins, 1.5 thick with 2 mm gaps, on both the barrels and the heads.
- I checked the motion over a full turn:
  - Every piston comes within 0.4 mm of the same top-dead-centre height.
  - At TDC the crown is 2.0 mm below the head (2.1 mm on cylinders 3 and 4).
  - At bottom dead centre the bottom of the piston skirt is 3.6 mm clear of everything turning with the crank.
  - The link rods swing up to 19.5° from the cylinder axis and the master rod up to 11.5°; each stays at least 1 mm clear of the inside of its piston.
  - The link rods never come near the other knuckle pins.
- The bolt-circle and wall checks pass. The thinnest walls are the tube walls and the wall under the second ring groove, both at 1.0 mm, which is the minimum for a machined part.
- The crank runs in plain bores (Ø12 H7/g6), with no ball bearings. It's an overhung single-throw crank: the master rod slides onto the crankpin from the rear.
- Not included unless you ask: spark plugs, intake and exhaust pipes, carburettor, ignition leads, propeller hub, the cam and valve gear inside, and a display stand.
- File names: `radial5-<part>-v1`.

**Size:** 42 components and about 94 mates is above the size the skill flags. I'd build it in 3 stages:
- **A.** The 11 parts, one at a time, each checked and saved.
- **B.** The moving mechanism: crankcase, crankshaft, rods, pins and pistons (20 components). Check the motion at 0/90/180/270°.
- **C.** The rest: cylinders, heads, tubes and rear cover (22 components).

**Alternatives:**
- **A. Master rod plus 4 link rods (default):** how real radials work. It needs 2 rod designs and 4 knuckle pins.
- **B. Slipper rods:** 5 identical rods, each with a shoe big end, held on the crankpin by two rings. Fewer kinds of part and equal strokes, but less like a full-size engine.

**Tip:** Next time, include the bore and stroke (or the target overall size and the crankcase diameter), plus the rotation direction. Those three set most of the other numbers.

Send now or change anything?
