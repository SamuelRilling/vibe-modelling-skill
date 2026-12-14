**Part:** 5-cylinder radial engine, display model · assembly of 9 custom parts, 37 instances · machined · Mode: normal · Detail: display

**Assembly**

| Field | Value | Status |
|---|---|---|
| Size | Ø200 circle over the rocker-box tops (R100); envelope 200 (X) × 190 (Z) × 96 (Y, crank tail −36 to nose +60) | Given ("about 200 across") → Resolved |
| Axes, origin | Origin on the crank axis in the cylinder plane · +Y = nose (crankcase is a revolve, axis vertical) · cylinder 1 along +Z, then every 72° | Proposed |
| Mechanism | Single-throw disc crank; master rod on cylinder 1; 4 link rods on knuckle pins in the master-rod hub, as real radials | Proposed |
| Motion, ground | Crankcase is ground; crankshaft turns, master rod, 4 link rods and 5 pistons follow | Given → Resolved |
| Driver | Angle crankshaft to crankcase · 0° = crankpin toward cylinder 1 (its TDC) · positive = counter-clockwise seen from the nose | Proposed |
| Fits | Journals, crankpin, knuckle and wrist pins H7/g6 · piston Ø23.9 in Ø24 H7 bore · spigot Ø30 H7/h7 · rod eyes 6 in 6.4 gap | Proposed |
| Explode | Reverse assembly, 8 steps (out = along own cylinder axis): plugs up 30 · heads + plugs out 80 · tubes out 30 · cylinders out 65 · pistons out 25 · link rods up 85 · master rod up 70 · crankshaft down 100 | Proposed |
| Materials | Aluminium 6061: crankcase, cylinders, heads, pistons · steel: crankshaft, rods, tubes, plug shells · machined, display only | Proposed |
| Colours | crankcase #7393bf (50% clear) · cylinder #aab4c0 (55% clear) · head #5c6570 · crankshaft #2f7fd1 · master rod #d2452e · link rod #e8743b · piston #e0a526 · tube #b87333 · plug #e8e4d8 | Proposed |
| Render | radial5-engine-v1.gif · 800 × 800 px · isometric · crank turns 360° in 36 frames · explode 12 frames per step · hold 1 s · 70 ms per frame (≈17 s loop) | Given (GIF) → Proposed |

**Interfaces:** main_journal_d 12 · crankpin_d 10 · throw 12 · master_rod_l 50 · link_rod_l 35 · knuckle_r 15 · knuckle_pin_d 4 · wrist_pin_d 5 · rod_eye_t 6 · bore_d 24 · pad_r 44 · spigot_d 30 · deck_r 74 · flange_d 48 · plug_thread M6 · tube_d 6 · tube_socket 6.4 × 4 · tube_y 32 · tube_offset 10 · tappet_r 36 · rocker_r 92

**Parts**

| Part | Qty | Shape and detail | Edges | ≈ Features |
|---|---|---|---|---|
| crankcase | 1 | Ø104 × 52 drum, 5 flats at pad_r, Ø76 cavity, Ø60 nose housing with 10 tappet bosses, rear boss, 10 M3 hex heads on rear face | R2 drum rims, R1 flat edges, C0.5 bores | 13 |
| crankshaft | 1 | Two Ø40 × 5 discs, crankpin, Ø12 journals, Ø40 × 5 prop-hub flange with 6 M3 hex heads, nose stub | R1 disc and flange rims, C0.5 journal ends | 7 |
| master-rod | 1 | Hub with two Ø40 × 3 flanges, 4 integral knuckle pins at 72°, 6-thick shank, small eye on the wrist pin | R0.5 outline edges, R2 shank-to-hub | 8 |
| link-rod | 4 | Ø10 eyes at 35 centres, 5-wide shank, 6 thick | R0.5 outline edges | 4 |
| piston | 5 | Ø23.9 × 24, open skirt, integral Ø5 wrist pin 10 below crown, 3 ring grooves | C0.3 crown edge | 5 |
| cylinder | 5 | Ø30 spigot, Ø48 base flange with 4 M3 hex heads, Ø29 core, 6 fins Ø40 × 1.2, Ø48 top flange | R0.5 fin tips, C0.5 bore ends | 5 |
| head | 5 | Ø30 core, 4 fins Ø44, Ø48 flange with 4 M3 hex heads, rocker box with 4 M2 screw heads, plug boss (nose side), exhaust stub (rear) | R0.5 fin tips, R1 rocker-box edges | 13 |
| pushrod-tube | 10 | Ø6 × 64 tube, Ø4 bore, 8 AF hex nut at each end; tappet boss to rocker box | C0.5 ends, C0.3 nut corners | 4 |
| spark-plug | 5 | M6 shank, 8 AF hex, Ø6 insulator, Ø3 terminal; 15 proud of the boss | C0.3 hex, R0.5 terminal | 4 |

**Added details** (on by default; say "drop" to remove):
- Prop-hub flange on the crank nose with 6 bolt heads.
- Rocker boxes on each head with 4 cover-screw heads; the pushrod tubes land in them.
- Exhaust stub on the rear of each head.
- 3 ring grooves on each piston, seen in the explode.

**Checks (computed)**
- Kinematics swept at 0.1°: strokes 24.0 (master), 24.06–24.20 (links); crown-to-deck min 2.0, which sets link_rod_l 35 (36 gives 1.2, 37 gives 0.2).
- Rod shanks stay within 6.6 of the bore axis at the spigot: 2.9 to the Ø24 bore.
- Piston skirt to crank discs min 3.4, to master-rod flanges min 12.2; rod sweep R32 inside the R38 cavity.
- Neighbours: base flanges 3.7 apart, fins 20, heads 39; flats 55.4 wide hold the Ø48 flanges.
- Bolt heads (M3 hex, BCD 38): ≥0.8 to the core, 1.8 to the flange rim; knuckle eyes 7.6 apart, 1 to the hub core.
- Tubes: 6.5 to flanges, 1.4 (nut) to the drum face, 4 to the plug; plug hex 3.4 under the rocker box.
- Exploded end state: every part clear, smallest gap 4.4 (piston skirt to pad); crankshaft 6 below the crankcase.

**Assumptions**
- Master-and-link-rod layout, like a real radial; link_rod_l 35 chosen by the sweep so every crown stops 2 mm under the deck.
- Display simplifications: one-piece crankcase and crank, solid master big end, integral knuckle and wrist pins, bolt heads as hex bosses without shanks; the explode passes inner parts through the translucent case.
- One plug per head on the nose side; pushrod tubes straight, parallel to each cylinder at Y 32 (real ones slant).
- Nose points +Y because the crankcase is built as a vertical revolve; the isometric view still shows the cylinder face.
- Bore 24 × stroke 24 keeps realistic proportions inside Ø200; crankcase and cylinders translucent so the pistons show running.

**Alternatives**
- Five rods on one crankpin, staggered along it: fewer parts, but the cylinders sit in rows 6 mm apart instead of one plane.
- Slanted pushrod tubes from the nose to the rocker boxes: truer look, one oblique plane per tube.
- Default: master and link rods, straight tubes.

**Build:** 9 part specs + 1 assembly spec; each part built by its own subagent, then the assembly by its own, then `make_gif.py` renders the GIF.

Send now or change anything?
