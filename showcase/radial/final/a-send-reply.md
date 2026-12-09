<!-- Final run A, reply to "send", verbatim. The run was paused once (user request) and resumed with "continue". The agent wrote its specs to showcase/radial/specs/; they are moved unchanged to a-specs/. -->

I wrote the v1 build spec: 9 part specs and 1 assembly spec, all with the values shown at send, unchanged. All 10 files pass `lint_spec.py` with 0 errors and 0 warnings. Nothing is built yet: as the spec writer I call no CAD tool, so the build is your next step.

Files are in `<repo>\showcase\radial\specs\` (new folder, not committed):

| File | Instances | Features | Volume (mm³) |
|---|---|---|---|
| `radial5-crankcase-v1.txt` | 1 (ground) | 19 | 197203.6 |
| `radial5-crankshaft-v1.txt` | 1 | 13 | 67378.2 |
| `radial5-master-rod-v1.txt` | 1 | 13 | 22485.0 |
| `radial5-link-rod-v1.txt` | 4 | 7 | 2318.4 |
| `radial5-piston-v1.txt` | 5 | 4 | 6145.0 |
| `radial5-cylinder-v1.txt` | 5 | 4 | 26857.7 |
| `radial5-head-v1.txt` | 5 | 12 | 33900.9 |
| `radial5-spark-plug-v1.txt` | 5 | 3 | 1426.7 |
| `radial5-pushrod-tube-v1.txt` | 10 | 2 | 949.4 |
| `radial5-engine-v1.assembly.txt` | 37 components | 83 mates | — |

Assembly EXPECT: 37 components, 83 mates, no interference at DRIVER 0/90/180/270°. piston1's origin should sit at Y 68.00 / 54.70 / 44.00 / 54.70.

Volumes include hand estimates for the fillets and chamfers, so each part EXPECT allows ±0.3 %.

**Handoff to the builder (from the skill):**
- Before starting, check that SolidWorks is running and the `solidworks-hjbaard` tool answers.
- Build each part in its own subagent, one at a time. Give it only the spec path and these rules:
  - follow the feature order and check volume and bbox after each step;
  - report every EXPECT item as pass/fail with the measured value;
  - save to the spec's file name;
  - report each deviation, and stop rather than improvise when the tool lacks an operation.
- Then build the assembly and check it against its EXPECT.
- Then render the GIF from the assembly spec and report its path.
- Never edit the specs, and stop rather than change an interface dimension.

**Problems to fix before rendering:**
- **The renderer named in the skill doesn't exist.** `skills/vibe-modelling-skill/scripts/make_gif.py` isn't there.
- **The existing renderer can't read this spec as written.** `showcase/make_gif.py` reads a JSON file, not the assembly spec. It also only moves parts along ±x/y/z, while every explode step here moves outward along an oblique cylinder or plug axis. Someone must either convert those directions into per-instance vectors in a `gif.json`, or extend the renderer.

**Where the spec differs from the reply table:**
- **Feature counts** came out higher than the "≈" figures shown. Every part is still under 25 features.
- **Corner fillets:** the crankcase's R5 corners are rounded in the pentagon sketch, not added as a separate fillet.
- **Crankcase chamfers:** the C1 chamfer is left off the front edge of the crankcase body, because the tappet bosses would touch it. It is on the back edge, the nose and the rear cover.
- **Bolt heads** are M5 socket heads (Ø8.5 × 5) with hex sockets.
- **Rod clearance:** a recheck that includes the rod beams' corners gives a bore clearance of at least 1.6 mm for the link rods and 3.4 mm for the master rod. Both are positive.
