<!-- Final run B, reply to "send", verbatim. The agent wrote its specs to final/c-specs/; renamed unchanged to b-specs/. -->

The build specs are written: 9 part specs and 1 assembly spec, and `lint_spec.py` reports 0 errors and 0 warnings on all 10. I haven't called the CAD tool; under the skill, the spec writer only hands the specs on.

**Files** (in `<repo>\showcase\radial\final\c-specs\`):

| Spec | Features | Volume (mm³) |
|---|---|---|
| radial5-crankcase-v1.txt | 16 | ≈ 241 150 (numerical) |
| radial5-crankshaft-v1.txt | 7 | ≈ 65 475 |
| radial5-master-rod-v1.txt | 9 | ≈ 24 540 |
| radial5-link-rod-v1.txt | 7 | ≈ 2 746 |
| radial5-piston-v1.txt | 4 | ≈ 8 061 |
| radial5-cylinder-v1.txt | 6 | ≈ 26 477 |
| radial5-head-v1.txt | 17 | ≈ 35 890 (numerical) |
| radial5-pushrod-tube-v1.txt | 2 | ≈ 1 126 |
| radial5-spark-plug-v1.txt | 4 | ≈ 1 249 |
| radial5-engine-v1.assembly.txt | 37 components · 83 mates | — |

The assembly's motion check is piston 1's pin centre at Z 68 / 54.70 / 44 / 54.70 at crank 0/90/180/270°.

Every value I showed you before send is unchanged. Only some clearances came out larger than I quoted. The bolt heads are placed with flats facing the radius, so the M3 heads clear the barrel and flange edge by 1.75 instead of 1.3. The nose bolts clear the tappet blocks by 2.5 and the nose boss by 3.5. One extra sweep found that a link rod sits at most 10.1 off-axis at the piston skirt bottom, against 12.4 inside the skirt.

**For the builder:**
- Check SolidWorks is running and the tool answers.
- Build one part per subagent, one at a time, in this order: crankcase, crankshaft, master rod, link rod, piston, cylinder, head, pushrod tube, spark plug. Each subagent gets only its spec path and follows the feature order. It checks bbox and volume after each step and reports every EXPECT item pass/fail with the measured value. It saves to the spec's file name and stops instead of improvising.
- Then the assembly, checked against its EXPECT, then the GIF.
- The GIF script isn't where the spec says. It is at `showcase/make_gif.py` and reads a `gif.json`; it isn't in the skill's `scripts/` folder and doesn't read the spec yet. The GIF step needs that script moved or adapted.
- Builders never edit a spec, and they stop and report instead of changing an interface dimension.

Should I start the SolidWorks build now?
