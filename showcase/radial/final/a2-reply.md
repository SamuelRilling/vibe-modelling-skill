<!-- Final run A2: rerun of run A on the tuned skill (147e30c), same prompt and wrapper, fresh Opus subagent. First reply, verbatim. -->

**Assembly:** 5-cylinder radial engine, display model · machined · Mode: normal · Detail: display

| Field | Value | Status |
|---|---|---|
| Size | Ø200 circle over the rocker-cover screws × 112 along the crank axis (exhaust stubs to prop nut, Y −40..72) | Resolved ("about 200 across") |
| Axes, origin | Origin on the crank axis in the cylinder plane. Crank axis +Y = nose (revolve convention, engine lies nose-up). Cyl 1 along +Z, the rest every 72° counter-clockwise seen from the nose | Proposed |
| Motion, ground | Crankcase is ground. Crankshaft turns about Y. Master rod on the crankpin, 4 link rods on its knuckle pins, pistons slide in the bores | Proposed |
| Driver | Crankshaft angle · 0° = crankpin at cyl 1 TDC · positive = counter-clockwise seen from the nose (the real radial sense) | Proposed |
| Explode | 1 rear cover down 50 · 2 pushrod tubes up 50 · 3 heads + plugs outward 100 · 4 cylinders outward 60 · 5 pistons outward 20 | Proposed |
| Materials | Al 6061: case, cover, cylinders, heads, pistons · steel 4140: crank, rods · brass: tubes · steel: plugs | Proposed |
| Render | radial5-engine-v1.gif · 800 × 800 · isometric · 720° in 72 frames · explode 12 frames/step · hold 1.5 s · 60 ms/frame (≈13 s loop) | Proposed |
| Colours | Case and cover grey, transparent 0.5 · cylinders dark, transparent 0.45 · heads aluminium · crank red · master rod blue · link rods green · pistons orange · plugs white · tubes brass | Proposed |

**Interfaces:** `crank_throw 11` · `bore_d 24` · `crankpin_d 10` · `main_journal_d 12` · `master_rod_L 44` · `link_rod_L 28.5` · `knuckle_r 16` · `knuckle_pin_d 4` · `wrist_pin_d 6` · `pad_r 40` · `spigot_d 30` · `base_bolt_bcd 38 (4 × M3)` · `head_flange_r 70` · `head_bolt_bcd 52 (4 × M3)` · `plug_thread_d 6` · `tube_d 6` · `tube_pos 34 front, ±10 side` · `cover_bolt_r 40 (5 × M3, at the corners)`

| Part | Qty | Shape and detail | Edges | ≈ Features |
|---|---|---|---|---|
| crankcase | 1 | Pentagon, 80 across flats × 50, R8 corners. Ø70 cavity open at the rear. 5 pads with Ø30 spigot hole and 4 × M3 tapped. Cam case Ø72, nose boss Ø36, 10 tube bosses | C0.5 outer, R1 pads | 16 |
| rear-cover | 1 | Pentagon 80 AF × 6, Ø30 bearing boss, 5 M3 socket heads, 4 mount lugs | C0.5 | 10 |
| crankshaft | 1 | Ø12 journals, two webs with R20 counterweights, Ø10 crankpin, Ø30 prop driver, M8 hex nut | R1 webs, C0.5 ends | 9 |
| master-rod | 1 | L 44, forked Ø40 big end, 4 knuckle pins Ø4 on R16 at 72° steps, I-section shank | R1 | 9 |
| link-rod | 4 | L 28.5, 4 thick, Ø10 ends, bores Ø4 / Ø6 | R0.5 | 4 |
| piston | 5 | Ø24 × 20, 2 ring grooves, Ø20 skirt bore, Ø6 wrist pin as a feature | C0.5 crown | 5 |
| cylinder | 5 | One revolve: bore 24, 6 fins Ø44 × 1.5, base flange Ø46 with 4 M3 socket heads, top flange Ø60, tapped | R0.5 fin tips, C0.5 | 9 |
| head | 5 | Flange Ø60 with 4 M3 heads, 4 fins Ø44, 2 rocker boxes with covers and 4 M2 screws, plug boss at the front, exhaust stub at the rear, 2 tube sockets | R1 boxes, C0.5 | 22 |
| spark-plug | 5 | Ø6 thread stub, 8 AF hex, Ø6 insulator, Ø3 terminal, 20 long | C0.3 | 3 |
| pushrod-tube | 10 | Tube Ø6/Ø4 × 52 with Ø8 end ferrules | C0.3 | 2 |

**Extra details I'm proposing (on by default):**
- Rocker boxes with screwed covers on each head.
- Exhaust stub at the rear of each head.
- Prop driver and hex nut on the crank nose.
- Mount lugs on the rear cover.
- Ring grooves on the pistons.

**Checks (computed, full turn in 0.5° steps):**
- **Pistons:** pin at TDC 54.8–55.3 and at BDC 32.7–33.0 across all 5. The crown peaks at 65.3, 4.7 below the head face at 70. The crown stays 7.7 inside the bore at BDC.
- **Moving parts:** skirt to master-rod flange ≥ 10.2. Counterweight R20 to skirt ≥ 2.7. Knuckle big ends (R ≤ 32) to the spigot ends (R35): 3. Link rods swing up to 30.4° and clear the skirt bore by 1.6.
- **Neighbouring cylinders:** Ø46 base flanges have 1 mm between them at R40. Head flanges have 22 mm.
- **Bolt heads:** base M3 heads sit 1.25 from the barrel and from the flange edge, and 1 below the first fin. Head M3 heads have the same clearances.
- **Pushrod tubes:** 1.8 to the top flange, 3 to the fins, 2.4 to the plug hex.
- **Explode:** cylinders clear the pistons by 9.7, and the heads clear the cylinders by 40.

**Assumptions:**
- A 5-cylinder radial has no straight line "across", so I read "about 200 mm across" as the Ø200 circle over the outermost points.
- Real master-and-link-rod layout. I tuned the link-rod length so all five TDCs land within 0.5 mm of each other.
- This is a display model, not a runnable engine: no valves, cams or bearings, and threads are cosmetic. Wrist and knuckle pins are features, not separate parts.
- Pushrod tubes run parallel to their cylinder, 34 in front of it. Real ones angle in from the cam case; parallel tubes keep each part on one axis.
- The crankcase and cylinders are translucent in the GIF, so you can see the pistons and rods moving.

**Alternatives:**
- **Default:** master rod plus 4 link rods, which gives true radial motion.
- All 5 rods side by side on a longer crankpin: one rod part and simpler mates, but the cylinders would be staggered 5 mm along the crank axis, which isn't how a radial works.

**Build:** 10 part specs and 1 assembly spec (38 components). Each part gets its own builder, then the assembly, then `make_gif.py` produces radial5-engine-v1.gif.

Send now or change anything?
