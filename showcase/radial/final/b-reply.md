<!-- Final run B, skill at 147e30c (v0.6.0 + "parts built around a revolve keep the axis vertical"). Same prompt and wrapper as run A. Fresh Opus subagent, first reply, verbatim. -->

**Assembly:** 5-cylinder radial engine, a working kinematic display model, machined · Mode: normal · Detail: display

| Field | Value | Status |
|---|---|---|
| Size | Ø200 across the head tops (r100 along each cylinder axis). 115 along the crank axis, from the plug tips to the prop-hub nose | Given / Proposed |
| Layout | Bore 30, stroke 24. 5 cylinders 72° apart. Crankcase seats at r48, barrel tops at r80, head tops at r100 | Proposed |
| Axes, origin | Origin on the crank axis in the cylinder plane (the crankcase origin). Engine axis +Y with the nose up. Cylinder 1 toward +Z; cylinders numbered CCW seen from the nose | Proposed |
| Motion, ground | Crankcase is ground and the crankshaft turns. A master rod on the crankpin drives piston 1; 4 link rods on its knuckle pins drive pistons 2–5 | Proposed |
| Driver | Crank angle. 0° = crankpin toward cylinder 1 (TDC); positive = CCW seen from the nose | Proposed |
| Explode | 1. heads + plugs outward along the cylinder axes, 100 · 2. pushrod tubes outward, 30 · 3. cylinders outward, 60. Pistons stay on their rods | Proposed |
| Materials | Aluminum 6061 for case, cylinders, heads, pistons and tubes. Steel 4140 for crank and rods; steel for plugs. Machined, ISO 2768-m | Proposed |
| Render | radial5-engine-v1.gif · 800 × 800 · isometric (looks at the nose) · 2 crank turns in 72 frames · 15 frames per explode step · hold 1 s · 60 ms per frame, ≈ 11 s loop | Proposed |
| Colours | Case blue #7393bf and cylinders grey, both 50% clear so the pistons show. Heads dark grey, crank red, master rod orange, link rods yellow, pistons green, tubes copper, plugs white | Proposed |

**Interfaces:** `crank_throw 12` · `main_journal_d 20` · `crankpin_d 14` · `knuckle_r 20` · `knuckle_pin_d 8` · `piston_pin_d 8` · `master_rod_L 56` · `link_rod_L 36.5` · `rod_t 8` · `flange_gap 8.4` · `bore_d 30` · `spigot_d 36` · `seat_r 48` · `head_seat_r 80` · `tube_d 7 at 33 forward, ±8 sideways` · `plug_thread M8×1` · every joint bore is +0.1 on Ø

| Part | Qty | Shape and detail | Edges | ≈ Features |
|---|---|---|---|---|
| crankcase | 1 | Pentagon prism, flats at r48, 56 deep. Cavity Ø84, 5 cylinder seats Ø36, nose boss Ø50 × 15, rear boss Ø40 × 8, 5 tappet blocks, 10 × M4 nose bolt heads | R10 vertex fillets, C1 bores and bosses | 16 |
| crankshaft | 1 | One revolve: Ø20 journals, Ø48 × 10 disc webs, Ø16 nose. Crankpin Ø14 at throw 12. Prop hub Ø44 × 6 with 6 × M4 heads | R1 web roots, C1 shaft ends | 8 |
| master-rod | 1 | Big end Ø14.1 between twin flanges Ø54 × 4. 4 integral knuckle pins Ø8 on R20, 72° apart. Shank 8 thick to a Ø14 eye | R2 shank roots, C0.5 bores | 10 |
| link-rod | 4 | Eyes Ø14 × 8 with Ø8.1 bores, 36.5 between centres, shank 6 wide | R1.5 shank roots | 5 |
| piston | 5 | Ø29.8 × 26, crown 3, skirt wall 2.5. Integral pin Ø8, 11 below the crown. 2 ring grooves 1 × 1 | C0.5 crown | 6 |
| cylinder | 5 | Spigot Ø36 × 6. Flange Ø54 × 5 with 6 × M3 hex heads on BCD 45. Barrel OD 36, bore 30. 7 fins Ø48 × 1.5 at 3.25 pitch | C0.5 flange, fins, top | 9 |
| head | 5 | Flange Ø54 × 4 with 6 × M3 heads, 3 fins Ø56, recess Ø30 × 3. Front rocker box with 2 tube bores. Rear M8 plug boss, side exhaust stub | C1 top, R1 rocker box | 19 |
| pushrod-tube | 10 | Ø7 × 52 tube with Ø9 × 3 collars at both ends, parallel to the cylinder axis | C0.5 ends | 4 |
| spark-plug | 5 | M8 thread × 8, hex AF10 × 5, insulator Ø7 × 12, terminal Ø4 × 4. Points rearward | C0.5 hex | 6 |

**Details I added (on by default):**
- A rocker box on each head with 4 × M3 cover-screw heads; the pushrod tubes go into it.
- A tappet block per cylinder on the crankcase front, where the tubes start.
- A nose-case bolt ring: 10 × M4 hex heads on BCD 64.
- A propeller hub Ø44 with 6 × M4 hex heads.
- An exhaust stub Ø12 on the side of each head.

**Checks (computed, 0–360° sweep):**
- **Strokes:** 24.00 (cylinder 1), 24.07 (cylinders 2 and 5), 24.26 (cylinders 3 and 4).
- **Pistons:** the highest crown reaches r79.3 against the barrel top at r80, leaving 0.7 mm plus the 3 mm head recess. The lowest skirt is at r28.8, 4.8 clear of the R24 webs.
- **Rods:** the master flanges stay ≥ 10.6 from any skirt and the link eyes ≥ 11.0. Rods sit at most 11.6 off-axis at the spigot mouth (bore r15), so 3.4 clear. The flanges sweep to r39 inside the r42 cavity.
- **Neighbours:** the Ø54 cylinder flanges at r48 are 56.4 apart (2.4 gap). The Ø48 fins at r57 are 67 apart.
- **Bolt heads:**
  - M3 on BCD 45: 1.3 to the barrel and 1.3 to the flange edge.
  - Nose M4: 2.9 to the boss and 1.9 to the tappet blocks.
  - Hub M4: 3 to the edge.
- **Tubes:** 1.5 to the case front, 2.5 to the head fins (1.5 at the collars). The tube bores leave a 1.4 wall.

**Assumptions:**
- The rods are a real radial set: one master rod plus 4 link rods. The link pistons' strokes differ by ≤ 0.26 mm, which won't show in the GIF.
- The engine is modelled nose up, with its axis vertical like every part built around a revolve. The isometric GIF then looks at the nose, rocker boxes and tubes. Installed, the axis would be horizontal.
- "About 200 across" is measured across the head tops. The plugs point rearward, so they don't add to it.
- Pins are integral: crankpin on the crankshaft, knuckle pins on the master rod, piston pins in the pistons. Every joint has 0.1 mm clearance on Ø, and the piston is Ø29.8 in a Ø30 bore.
- Display only: no valves, rockers, cam or ignition leads. The rocker boxes are closed blocks. The tubes run parallel to the cylinders, where real ones angle in from the nose.

**Alternatives:**
- **Default:** master rod + link rods, as above.
- Five identical slipper rods on one crankpin: all strokes exactly 24.00 and one fewer part, but less authentic.
- Tubes angled in from the nose case like the real engine: needs angled planes in the head and the case, about 6 more features.

**Build:** 9 part specs and 1 assembly spec (37 components, 83 mates). Each part is built in its own subagent, then the assembly, then `make_gif.py` makes the GIF. `make_gif.py` is currently at `showcase/make_gif.py`; it isn't in the skill's `scripts/` folder yet.

Send now or change anything?
