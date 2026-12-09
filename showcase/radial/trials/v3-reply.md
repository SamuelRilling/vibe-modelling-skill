<!-- Trial V3 (V2 + " Display model: add the non-functional detail a real engine shows: cylinder-head fins, pushrod tubes, bolt heads, fillets and chamfers."). Fresh Opus subagent, first reply, verbatim. The agent hit a usage limit mid-reply and was resumed with "continue" before it answered. -->

**Part:** 5-cylinder radial engine display model. It is an assembly of 11 custom parts (42 instances): crank-driven master rod, 4 link rods and 5 pistons, CAD only. Mode: strict

**Too big for one build pass.** The build will be about 95 mates and 11 part files. I propose building it in 2 stages from this one spec:
- **Stage 1:** crankcase, cover, crankshaft, rods, pins, pistons and finned barrels. Animate it and check the motion at 0/90/180/270°.
- **Stage 2:** heads, pushrod tubes and bolt heads.

Every part has 25 features or fewer.

**Assembly**

| Field | Value | Status |
|---|---|---|
| Size | Ø199.6 circumscribed. Bbox X −99.6..99.6, Y −92.9..98, Z −34..56 | Given (~200) → Proposed |
| Units and tolerances | mm. ISO 2768-m. All fits modelled at nominal size | Proposed |
| Axes | Crank axis = Z, with +Z = front (prop). Cylinder 1 points up (+Y). Cylinders 2–5 are every 72°, counterclockwise seen from the front | Proposed: conventional layout, all rods in one plane |
| Origin | On the crank axis, in the rod plane (z = 0) | Proposed: every rod, pin and piston is centred on this plane |
| Ground | crankcase | Proposed |
| Motion | Crank turns positive, counterclockwise seen from the front. 0° = crankpin up, cylinder 1 at top dead centre | Given → Proposed |
| Pistons follow | Master rod drives cylinder 1. Link rods drive cylinders 2–5 | Proposed (alternatives below) |
| Stroke check | Piston 1 pin at 64 / 50.6 / 40 / 50.6 at 0/90/180/270°. Link pistons run 39.4..63.8 (simulated) | Proposed |
| Explode (reverse of assembly order) | 1. tubes, outward along their cylinder axis, 60. 2. heads, outward 45. 3. barrels, outward 30. 4. gudgeon pins, front 30. 5. pistons, outward 20. 6. cover, back 50. 7. knuckle pins, front 25. 8. link rods, back 40. 9. master rod, back 70. 10. crank, back 110 | Proposed |
| Materials | 6061 aluminium: case, cover, barrels, heads, pistons, tubes. 7075 aluminium: rods. 4340 steel: crank and pins | Proposed |

**Interface dimensions (shared by name)**

| Name | Value | Fit |
|---|---|---|
| main_journal_d | Ø12 | H7/g6 in the case and cover bores |
| crank_throw | 12 (stroke 24) | — |
| crankpin_d | Ø10 | H7/g6 in the master rod |
| rod_cc | 52 | Master rod, centre to centre |
| knuckle_r / knuckle_pin_d | 16 / Ø4 | H7/g6 |
| link_cc | 36 | Chosen so the link pistons' top dead centre is within 0.5 of the master's |
| gudgeon_d | Ø6 | H7/g6 |
| bore_d | Ø22 H7 | Piston Ø21.8, so 0.1 clearance per side keeps the interference check clean |
| pad_r | 43 from the crank axis | Barrel flange seat |
| spigot_d | Ø26 | H7/g6 |
| deck_r | 76 from the crank axis | Barrel top = head seat. Piston crown at top dead centre is at 74, so 2 clearance |
| tube_d / tube position | Ø6. Tube axes are parallel to the cylinder at z 29, ±7 to each side | Tube end faces sit on the floor of their socket |

**Parts.** Every part's origin sits on its interface. Radial parts have +Y pointing outward along their cylinder axis.

| Part | Features (position from the part origin) | Edges |
|---|---|---|
| crankcase | **Body:** one revolve about Z. Drum Ø96 from z −20 to 20. Cavity Ø76 from z −20 to 16, open at the rear. Cam housing Ø80 from z 20 to 34. Nose Ø24 from z 34 to 44. Bore Ø12 from z 16 to 44. **Pad:** flat cut 43 from the axis, through all, patterned 5× at 72°. **Spigot hole:** Ø26 from the pad into the cavity, on the cylinder axis, patterned 5×. **Tube sockets:** 2× Ø6 at (±7, z 29), cut from a plane 41 out, blind to 36 from the axis, patterned 5× | R2 on the drum front edge. R1 at the housing and nose steps. Chamfer 0.5 on the bore and pad edges |
| cover | Revolve: disc Ø96 × 4 (z 0..−4), rear boss Ø24 × 10, bore Ø12 through. The same 5 pad flats at 43, so its outline matches the case. Hex bolt heads 5× M3 (5.5 across flats × 2) on the rear face, on an 86 bolt circle, at 36° + 72°k | Chamfer 1 on the outer rear edge, 0.5 on the bore |
| crankshaft | **Rear and front revolves about Z:** journal Ø12 from z −34 to −12.5. Disc webs Ø56 × 6 at z ±6.5..12.5. Front journal Ø12 from z 12.5 to 46. Nose Ø8 from z 46 to 56. **Crankpin:** Ø10 at (0, 12), running between the webs | R1 where the journals and crankpin meet the webs. Chamfer 0.5 on the web rims and nose |
| master-rod | **Big end:** Ø44 × 12, symmetric about the mid-plane. **Groove cut:** 6 wide (z ±3), from R10.5 to R22. **Shank:** 6 thick, from y 8 at 10 wide to y 52 at 8 wide, joined to a Ø14 small-end boss. **Holes:** Ø10 at the origin, Ø6 at (0, 52), knuckle hole Ø4 at (−15.22, 4.94), patterned 4× at 72° | R2 where the shank meets the big end. Chamfer 0.5 on the plate rims |
| link-rod (×4) | **Body:** circles R5 at the origin and R6 at (0, 36), joined by tangent lines, 5.6 thick about the mid-plane (gap 6, so 0.2 per side). **Holes:** Ø4 and Ø6 | Chamfer 0.3 on the outline |
| piston (×5) | **Revolve:** OD 21.8. Crown at y +10, skirt at −8, so 18 tall. Bore Ø17.8 up to y 7 (crown 3 thick). 2 ring grooves 1 × 0.8 at y 7–8 and 4.5–5.5. **Gudgeon hole:** Ø6 through, along local Z | Crown chamfer 0.5, part of the revolve |
| barrel (×5) | **Revolve:** origin = pad face. Spigot Ø26 from y −8 to 0. Base flange Ø38 from 0 to 4. Core Ø30. 6 fins Ø46 × 1.2 centred at y 9.5, 13, 16.5, 20, 23.5, 27. Top flange Ø38 from 30 to 33. Bore Ø22 through. **Hex bolt heads:** 4× M3 on the base flange, on a 30 bolt circle, at 45° + 90°k | Chamfer 0.5 on the flange rims and bore ends. Fin tips square (1.2 is too thin to round) |
| cylinder-head (×5) | **Revolve:** origin = seat face. Flange Ø38 × 3. Core Ø32 up to y 22, so the top is 98 from the crank axis. 5 fins Ø50 × 1.2 centred at y 8, 11, 14, 17, 20. **Hex bolt heads:** 4× M3 on the flange, on a 30 bolt circle, at 45° + 90°k. **Rocker box:** x ±11, y 12..22, extruded from z 0 to 34. **Tube holes:** 2× Ø6 at (±7, z 29), blind 3 into the box underside | Chamfer 1 on the top outer edge. R2 on the 2 front vertical box edges |
| pushrod-tube (×10) | Revolve: OD 6, ID 4, 55 long. It runs from the socket floor (36 from the crank axis) to the head hole floor (91) | Chamfer 0.3 on the ends |
| knuckle-pin (×4) / gudgeon-pin (×5) | Ø4 × 12 / Ø6 × 20, as revolves | Chamfer 0.3 / 0.5 |

**Assumptions:**
- I worked backwards from your ~200 mm size. Bore 22, stroke 24 and head tops 98 mm from the crank axis give a 199.6 mm outer circle.
- "Bolt heads" are modelled as non-functional hex bosses that are part of each part: no holes and no separate fasteners.
- The 10 pushrod tubes run straight and parallel to their cylinders, in front of the fins. The closest clearance is 1.8 mm, to the head fins.
- The crankshaft is one piece with disc webs, the model-engine style. A real master rod with a solid big end needs a split crank to assemble; that doesn't matter for a display model.
- At bottom dead centre the piston skirt drops 3.6 mm below the barrel spigot. It still clears the crank webs by 3.4 mm, the closest gap in the mechanism.
- Other checked clearances: master-rod plates to the spigot 1.0, link eyes to the master hub 0.5, rod sides to the crank webs 0.5, fins of neighbouring cylinders well apart.

**Alternatives:**
- **A (default):** master rod plus 4 articulated link rods. This is how real radials work, and all 5 cylinders sit in one plane.
- **B:** 5 plain rods side by side on a 30 mm crankpin. Simpler, with no knuckle pins, but the cylinders end up staggered front to back, which is not authentic.
- **Bolts:** cosmetic heads (default), or 45 separate M3 bolt parts (about 90 more mates) so the bolts also come apart in the exploded view.

**Tip:** Next time, give the bore and stroke (or a reference engine) and the bolt style. Those two choices set about 70% of this table.

Send now or change anything?
