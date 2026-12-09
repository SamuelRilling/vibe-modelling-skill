<!-- Trial V1 (baseline). Prompt: "Model a 5-cylinder radial engine I can animate and explode: the crankshaft turns and all five pistons follow. About 200 mm across, finned cylinders." Fresh Opus subagent, first reply, verbatim. -->

**Assembly:** 5-cylinder radial engine for animation and explode · 10 custom parts, 32 instances · machined metal, display model · Mode: normal

| Field | Value | Status |
|---|---|---|
| Size | Ø200 circle through the head tops → about 200 W × 194 H × 69 deep | Resolved |
| Motion | Crank turns 360°. Pistons follow through a master rod (cyl 1) and 4 link rods, as in real radials | Proposed |
| Ground | Crankcase | Proposed |
| Origin / axes | On the crank axis, in the cylinder plane. +Y toward cyl 1 (top), +Z front (prop end) | Proposed |
| Driver | Crank angle. 0° = crankpin toward cyl 1 (master at TDC). Positive = clockwise seen from the rear; cylinders numbered in that direction from the top | Proposed |
| Explode | Starburst: each cylinder moves 60 mm and each piston 35 mm outward along its own bore axis. Then cover, front crank and rod set move forward, rear crank moves back | Proposed |
| Units | mm | Proposed |

**Interfaces** (one name, one value, used in every part)

| Name | Value |
|---|---|
| stroke / throw | 22 / 11 |
| crankpin_d | 12 |
| main_d | 14 (crank journals ↔ case and cover bores) |
| bore_d | 26 |
| spigot_d | 30 (cylinder spigot ↔ case pad bore) |
| pad_r | 44 (crank axis to each pad face) |
| flange_bcd | 38, 4× M3 at 45°: Ø3.4 in the flange, M3 tapped 6 deep in the pad |
| cover_bcd | 84, 5× M3 at the pentagon corners: Ø3.4 in the cover, M3 tapped 8 deep in the case |
| wrist_pin_d / knuckle_pin_d | 7 / 5 |
| master_L / knuckle_r / link_l | 60 / 19 / 41 (link_l = master_L − knuckle_r) |
| rod_t / cheek_gap | 6 / 6.4 |

**Parts**

| Part | Qty | Key sizes | Material |
|---|---|---|---|
| crankcase | 1 | Pentagonal prism: apothem pad_r, 48 long, centred on the cylinder plane. Ø76 cavity open to the front, 40 deep (rear wall 8). Rear main bore. 5 pad bores Ø30. 20 pad holes, 5 front holes | 6061 |
| front-cover | 1 | Pentagon, apothem 44 × 6 thick, main bore, 5× Ø3.4 | 6061 |
| cylinder | 5 | One revolve: spigot Ø30 × 6, flange Ø46 × 4, barrel Ø32 up to R100 with a closed head. Bore Ø26, blind to R84. 11 fins Ø52 × 1.5 at 4 mm pitch (R56–96), built as one fin plus a pattern. 4× Ø3.4 flange holes | 6061 |
| piston | 5 | Ø26 × 22. Pin axis 12 below the crown, crown 3 thick. Hollow Ø22 from below. Pin bosses with 7 between them, pin bore Ø7 | 6061 |
| wrist-pin | 5 | Ø7 × 25 | steel |
| crank-front | 1 | Disc web Ø60 × 6. Front journal Ø14 × 32 (sticks out 15 past the cover). Crankpin Ø12 × 20, 11 off-axis | steel |
| crank-rear | 1 | Disc web Ø60 × 6 with a Ø12 crankpin bore. Rear journal Ø14 × 11 | steel |
| master-rod | 1 | Big end Ø20 × 12.4 with two cheeks Ø48 × 3 (cheek_gap between them). 4 knuckle holes Ø5 on R19 at 72° steps. Shank and small eye Ø12, 6 thick | steel |
| link-rod | 4 | Eyes Ø10 and Ø12, 41 centre to centre, 6 thick | steel |
| knuckle-pin | 4 | Ø5 × 12.4 | steel |

**Checks (computed):**
- **Pistons and heads:** with link_l = 41, the link pistons reach TDC at 70.6–70.9 against 71.0 for the master, with strokes of 22.03–22.11. Every crown clears the head by at least 1.0 mm.
- **Crank and pistons:** the cheeks reach R35 and the webs R30, inside the R38 cavity. Piston skirts never go below R38.5, so the crank and pistons can't touch.
- **Spacing:** neighbouring cylinders have at least 14 mm between their flanges and fins.
- **Case wall:** 6 mm at the pads. The 6 mm deep pad holes leave 2.4 mm to the cavity.
- **Warning:** the flange holes sit 4 mm from the flange edge (1.2 × Ø). That is under the 1.5× guideline for bolted joints, which is fine for a display model. Growing the flange to Ø48 would fix it.

**Assumptions:**
- "About 200 mm across" → a Ø200 circle through the head tops. Bore × stroke 26 × 22 (58 cc total) is sized to fill it.
- The crankshaft is split at the crankpin (front + rear halves) so the one-piece master rod can go on, and come off in the explode.
- Display model only: no valves, pushrods, cam, spark plugs or prop hub. Fasteners and bearings are not modelled, and the mains are plain bores.
- Mating diameters are modelled equal, so the mates stay clean. Real fits would be H7/g6 for running fits and H7/p6 for the crankpin in the rear web.
- Fins are plain annular rings. The lower 7 mm of the barrel has no fins, leaving room for M3 nuts.

**Alternatives:**
- **A (default):** master rod + 4 link rods. Real radial kinematics, 10 part types.
- **B:** slipper rods. 5 identical rods with shoes on the crankpin, held by 2 rings. One rod part and identical strokes, but less like a full-size radial, and the shoes need clearance checked as they swing.

**Scale:** about 32 instances and 65 mates. I'll build in 3 stages and check the motion after each:
1. Case, cover and crank.
2. Master rod with cylinder 1 and piston 1.
3. Link rods and cylinders 2–5, then the explode.

The radial explode directions don't match the spec's up/down/front axes, so the spec will write them as "outward along cylN Bore axis".

**Tip:** next time, say which visible details matter (rocker boxes, plugs, prop) and whether it will ever be printed.

Send now or change anything?
