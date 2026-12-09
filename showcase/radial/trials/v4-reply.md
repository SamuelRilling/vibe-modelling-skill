<!-- Trial V4 (minimal). Prompt: "Model a radial engine I can animate." Fresh Opus subagent, first reply, verbatim. -->

**Part:** 5-cylinder radial engine for animation · assembly (crankcase, crankshaft, master rod, link rods, pistons) · aluminum 6061 · Mode: normal

| Field | Value | Status |
|---|---|---|
| Layout | Single-row, 5 cylinders, one master rod plus 4 link rods | Proposed |
| Envelope | ≈ Ø245 × 66 mm (desk display scale) | Proposed |
| Material / process | Aluminum 6061, machined (sets the mass for the motion study) | Proposed (default) |
| What moves | The crankshaft turns and the rods and pistons follow. Ground: crankcase | Proposed |
| Driver | Crank angle; 0° = master piston at TDC | Proposed |
| Orientation / origin | Crank axis vertical (+Y = prop side), master cylinder toward the front (+Z). Assembly origin on the crank axis at the crankcase rear face. Each part's origin is on its own pivot axis | Proposed |
| Parts | Crankcase (cylinders built in), crankshaft, master rod, link rod ×4, piston ×5: 5 part files, 12 instances | Proposed |
| Bore × stroke | `bore_d` 40 × 40 stroke (`crank_throw` 20) | Proposed |
| Crankshaft | Single overhung throw. `main_journal_d` 16, with a 10 mm stub out the back for a handle or motor. Web 8 mm thick with an R38 counterweight. `crankpin_d` 14 × 7 long | Proposed |
| Master rod | `rod_L` 80 centre to centre. Big-end flange Ø62 × 6 with a Ø14.1 crankpin bore. 4 knuckle holes (`knuckle_d` 6) on `knuckle_r` 24, spaced 72°. Small end `wrist_d` 10 | Proposed |
| Link rods | `link_L` 56 centre to centre, 6 mm thick. Eyes Ø14 / Ø18 with Ø6 / Ø10 bores. They sit on top of the master flange | Proposed |
| Pistons | Ø39.8 × 25 hollow cup: crown 5, wall 3. Ø10 wrist hole 15 mm below the crown | Proposed |
| Crankcase | Drum Ø120 outside / Ø110 inside × 56 tall. Rear wall 6 mm with a Ø30 bearing boss and a Ø16.1 main bore. 5 barrels Ø48, 72° apart: bore 40, closed head 5 mm thick, axes in the plane Y = 28. Front open | Proposed |
| Joints | Pin joints are holes lined up on the same axis (concentric mates); there are no separate pin parts. Each shaft is 0.1 mm smaller than its bore so the interference check stays clean | Proposed |

**Assumptions:**
- "Animate" means a SolidWorks assembly with a motion study, driven by one angle mate on the crankshaft.
- 5 cylinders is the smallest common radial. 7 or 9 only changes pattern counts.
- Link rods are 56 mm, not 80, so all five pistons reach TDC within 1 mm of each other. I calculated it: the link-rod pistons peak 99.1–99.7 mm from the crank axis and the master piston at 100 mm.
- That leaves at least 2.3 mm between each piston and its cylinder head at TDC.
- Link rods swing up to 26.6° and still clear the piston skirt.
- Link rods sit 7 mm above the master rod's plane instead of inside a forked big end. This is simpler, and their small ends still fit inside the pistons.
- The crankcase front is open and the crank is supported only from the rear, so you can see the whole linkage while it runs.
- Stage 1 is only the moving parts and what holds them. Cooling fins, valves, pushrods, cam ring, front cover and prop shaft are stage 2 because they are mostly about looks.

**Alternatives:**
1. **Master rod + link rods, 5 cylinders (default):** this is how real radials work and gives the classic motion.
2. **All 5 rods on one long crankpin**, each cylinder in its own offset plane: simpler geometry, but not how real radials are built.
3. **7 or 9 cylinders:** same part files with more copies. More impressive, but the engine gets bigger.

**Tip:** Next time, give the cylinder count and the overall size (desk model or scale replica).

Send now or change anything?
