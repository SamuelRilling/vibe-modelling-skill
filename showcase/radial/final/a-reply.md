<!-- Final run A, skill v0.6.0 (a70f7ed). Prompt: "Model a 5-cylinder radial engine, about 200 mm across, and make a GIF of it running and exploding: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs, bolt heads, fillets and chamfers." Fresh Opus subagent, same wrapper as the trials. First reply, verbatim. -->

**Assembly:** a 5-cylinder radial engine with a master rod and 4 link rods, about 200 mm across. Display model with a running-and-exploding GIF · Mode: normal · Detail: display

| Field | Value | Status |
|---|---|---|
| Size | Ø200 over the head tops (Ø≈208 over the spark plugs) · ≈117 deep, from the rear bolt heads to the nose nut | Given / Proposed |
| Axes, origin | Origin on the crank axis, in the cylinder plane · +Z = front (prop side) · cylinder 1 up · cylinders 1–5 every 72°, clockwise seen from the front | Proposed |
| Motion, ground | Crankcase is ground · crankshaft turns · master rod + 4 link rods drive 5 pistons sliding in their bores | Given / Proposed |
| Driver | Crank angle · 0° = crankpin toward cylinder 1 (TDC) · positive = clockwise seen from the front | Proposed |
| Mechanism | Bore 28 · stroke 24 · master rod 56 between centres · knuckle radius 18 · link rods 38.5 | Proposed |
| Explode | 1: plugs move 20 out along their own axes · 2: heads, tubes and plugs move 80 out along the cylinder axes · 3: cylinders move 50 out | Proposed |
| Materials | Al 6061 for case, cylinders, heads, pistons · steel 4140 for crank and rods · brass tubes · steel plugs | Proposed |
| Colours | Case steel-blue, 0.55 transparent · cylinders grey, 0.6 transparent, so the pistons show · heads dark grey · crank red · master rod orange · link rods yellow · pistons blue · plugs white · tubes copper | Proposed |
| Render | radial5-engine-v1.gif · 800 × 800 px · isometric · 2 crank turns in 72 frames · explode 15 frames per step · hold 1 s · 70 ms per frame (loop ≈12 s) | Proposed |

**Interfaces:** `crankpin_d 14` · `main_d 20` · `throw 12` · `rod_l 56` · `knuckle_r 18` · `link_l 38.5` · `knuckle_pin_d 6` · `wrist_pin_d 6` · `bore_d 28` · `piston_d 27.8` · `spigot_d 34` · `pad_r 42` · `cyl_top_r 84` · `plug_thread M10×1` · `tube_d 8` · `tube_pos z 33, ±9 lateral`

| Part | Qty | Shape and detail | Edges | ≈ Features |
|---|---|---|---|---|
| crankcase | 1 | Pentagonal prism, 42 to each flat, Z −28..40 · one Ø34 spigot hole per flat · Ø50 nose · Ø70 rear cover · 10 tappet bosses · 10 + 8 M5 bolt heads | R5 corners, C1 | 16 |
| crankshaft | 1 | Ø20 main journals · 2 counterweighted webs (R26 / R13) · Ø14 crankpin at 12 throw · Ø60 prop hub with 6 M5 bolt heads · nose nut 24 across flats | R1 web roots, C0.5 | 9 |
| master-rod | 1 | Ø46 big end: two 5 mm flanges carrying 4 integral Ø6 knuckle pins on R18 · 10 × 10 beam · Ø16 small end at 56 | R2, C0.5 | 11 |
| link-rod | 4 | 6 thick · Ø12 eye on a knuckle pin · 7-wide beam · Ø14 small end · 38.5 between centres | C0.5 | 5 |
| piston | 5 | Ø27.8 × 24 · crown 12 above the pin · 3 ring grooves · Ø22 skirt pocket · Ø6.2 pin bore | C0.5 crown | 3 |
| cylinder | 5 | One revolve: Ø34 spigot, Ø50 flange, liner from r 42 to 84, 8 fins Ø46 × 1.5 at 3.5 pitch · 4 M3 base nuts | C0.3 fin tips | 4 |
| head | 5 | Ø44 × 16 body with 3 fins Ø56 · front rocker box 32 × 21 × 12 with 4 M3 cover screws · plug boss on the side · Ø28 chamber recess | R2 rocker box, C0.5 | 10 |
| spark-plug | 5 | M10 shank · hex 11 across flats · Ø7 white insulator · Ø4 terminal · sticks out 16 | C0.5 hex | 3 |
| pushrod-tube | 10 | Ø8 × 48 tube with a Ø10 × 3 ferrule at the crankcase end | C0.3 | 2 |

**Added details (on by default):** piston ring grooves · counterweighted crank webs · prop hub with bolt heads and nose nut · rocker boxes with cover screws · tappet bosses and rear accessory cover.

**Checks (computed):**
- Link-rod pistons reach TDC at 67.97–68.34 and BDC at 43.92–44.16 (master: 68.0 / 44.0), so the crown stays at least 3.66 mm from the head.
- Rod angle off the cylinder axis: master 12.4°, link rods up to 23.4°. Over a full turn in 0.1° steps, the rod beams clear the bore walls by at least 1.96 mm.
- Moving-part clearances: big end to case wall 4.0 · knuckle eyes to case wall 3.0 · webs to piston skirts 5.9 · link eye to master core 1.0 · small end to piston pocket roof 1.0.
- Clearances between neighbouring cylinders: flange to flange 8.9 · fin to fin 23.9 · pushrod tube to head fins 2.2 · tappet boss to flange 2.0.
- Each crankcase flat is 53.8 wide after the R5 fillets, against a Ø50 cylinder flange: 1.88 left each side. The M3 base nuts are 1.25 from the liner and 0.82 from the flange edge.

**Assumptions:**
- "About 200 mm across" is measured over the head tops. The plugs sit on each head's clockwise side and reach Ø≈208.
- I used the real master-and-link-rod layout. The knuckle pins are part of the master rod; there are no separate wrist or knuckle pins.
- Display proportions only: no valves, cams, carburettor or wiring. The pushrod tubes run parallel to each cylinder (real ones angle inward).
- Every running pin and bore pair has 0.2 mm diametral clearance, so the interference checks come out clean.
- The case and cylinders are translucent in the GIF so you can see the pistons and rods move.

**Alternatives:**
- **Master rod + link rods** (default): looks and moves like a real radial; the link-rod strokes stay within 0.4 mm of the master's.
- Five plain rods side by side on one long crankpin, with the cylinders staggered front to back: simpler to assemble, but less authentic.

**Build:** 9 part specs and 1 assembly spec (37 components, 83 mates). Each part is built in its own subagent, then the assembly, then `make_gif.py` renders `radial5-engine-v1.gif`.

Send now or change anything?
