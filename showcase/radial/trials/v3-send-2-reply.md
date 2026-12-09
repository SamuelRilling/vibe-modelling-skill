<!-- Trial V3, round 2: reply to the second "send" (after the change turn in v3-send-1-reply.md). Verbatim. The agent wrote its spec files to a session scratchpad; they are copied unchanged to v3-specs/ (ALL.txt, a concatenation, is not copied). -->

I've written the v1 build spec for the radial engine with the fixes you approved: 11 part specs plus the assembly spec. All 12 pass the repo's format check with no errors or warnings. Nothing has been modelled in SolidWorks yet; this is what the builder works from.

Volumes come from scripts, checked against `geometry.py` for the turned parts. Fillets and chamfers are estimated by hand, so allow about ±0.3% on the master rod and ±0.1% on the crankcase. The motion target is piston 1 pin at Y = 64 / 50.6 / 40 / 50.6 at crank angles 0/90/180/270°.

**Notes for the builder:**
- Check that SolidWorks is running and the SolidWorks tool answers before starting.
- Build one part at a time, check it against its EXPECT line and save it before the next.
- Build in two stages:
  - Stage 1: crankcase, cover, crankshaft, rods, pins, pistons and barrels, then a motion check at 0/90/180/270°.
  - Stage 2: heads, pushrod tubes and the remaining detail.
- Never edit the spec. Build the nearest equivalent and list each difference.
- Stop and report instead of changing a shared interface dimension.
- Pattern copies are named by cylinder number (for example "Spigot hole 3", "Knuckle hole 4", "Tube sockets 2 a"). The mates use those names, so they have to exist in the parts.

Files are in `<scratchpad>\spec\`:
- `radial5-crankcase-v1.txt`
- `radial5-cover-v1.txt`
- `radial5-crankshaft-v1.txt`
- `radial5-master-rod-v1.txt`
- `radial5-link-rod-v1.txt`
- `radial5-knuckle-pin-v1.txt`
- `radial5-piston-v1.txt`
- `radial5-gudgeon-pin-v1.txt`
- `radial5-barrel-v1.txt`
- `radial5-cylinder-head-v1.txt`
- `radial5-pushrod-tube-v1.txt`
- `radial5-engine-v1.assembly.txt`

The whole set in one file: `<scratchpad>\spec\ALL.txt` (about 330 lines). The scratchpad can be cleared, so copy the files somewhere permanent if you want to keep them.

| Part | Features | Holes | Bounding box (mm) | Volume (mm³) |
|---|---|---|---|---|
| crankcase (fixed part) | 10 | 16 | X −47.49..47.49, Y −48..43, Z −20..44 | 153240 |
| cover | 8 | 1 | X −47.49..47.49, Y −48..43, Z −14..0 | 29124 |
| crankshaft | 5 | 0 | X −28..28, Y −28..28, Z −34..56 | 37240 |
| master-rod | 10 | 6 | X −22..22, Y −22..59, Z −6..6 | 12633 |
| link-rod ×4 | 6 | 2 | X −6..6, Y −5..42, Z −2.8..2.8 | 1545.5 |
| knuckle-pin ×4 | 2 | 0 | Ø4 × 12 | 149.7 |
| piston ×5 | 2 | 1 | Ø21.8 × 18 | 2757.4 |
| gudgeon-pin ×5 | 2 | 0 | Ø6 × 20 | 561.0 |
| barrel ×5 | 9 | 1 | X −23..23, Y −5..33, Z −23..23 | 23595.6 |
| cylinder-head ×5 | 11 | 2 blind | X −25..25, Y 0..22, Z −25..34 | 30310.5 |
| pushrod-tube ×10 | 2 | 1 | Ø6 × 55 | 862.3 |
| **Assembly** | — | — | 42 components, 94 mates (crank angle mate included), 41 explode steps, no interference expected at 0/90/180/270° | — |
