<!-- Final run A2, reply to "send", verbatim. The agent wrote to final/b2-specs/ with its lint output in b2-lint.txt; renamed to a2-specs/ (files unchanged) and lint re-run into a2-lint.txt. -->

I wrote the build specs for radial5 v1 and handed nothing to SolidWorks: the skill keeps the spec writer away from CAD tools. One blocker for the GIF: `scripts/make_gif.py` does not exist in `skills/vibe-modelling-skill/scripts/`, which only has `geometry.py` and `lint_spec.py`. The parts and the assembly can be built, but the GIF step can't run until that script exists.

All 11 specs pass `lint_spec.py` with 0 errors and 0 warnings. They are in `<repo>\showcase\radial\final\b2-specs\`. I used a new `b2-specs` folder because `b-specs` already held another run's files, which I left untouched; the lint output is in `b2-lint.txt` next to it.

| Spec | Features | Volume mm³ |
|---|---|---|
| radial5-crankcase-v1.txt (ground) | 18 | 191379.8 |
| radial5-rear-cover-v1.txt | 12 | 42063.0 |
| radial5-crankshaft-v1.txt | 10 | 25516.6 |
| radial5-master-rod-v1.txt | 10 | 9737.9 |
| radial5-link-rod-v1.txt (×4) | 5 | 833.8 |
| radial5-piston-v1.txt (×5) | 4 | 4740.6 |
| radial5-cylinder-v1.txt (×5) | 7 | 26433.8 |
| radial5-head-v1.txt (×5) | 19 | 37645.8 |
| radial5-spark-plug-v1.txt (×5) | 3 | 608.4 |
| radial5-pushrod-tube-v1.txt (×10) | 2 | 990.5 |
| radial5-engine-v1.assembly.txt | 38 components, 86 mates | — |

The assembly spec carries the driver, the 5-step explode, colours, and the render line (`radial5-engine-v1.gif · 800 × 800 px · isometric · 720° in 72 frames · explode 12 frames per step · hold 1.5 s · 60 ms per frame`). Its EXPECT gives piston 1 and piston 2 positions at 0, 90, 180 and 270°. I checked the volumes numerically, and the two revolves I re-ran through `geometry.py` match.

Every value from the proposal is unchanged. A few details the proposal didn't show, now fixed in the specs:
- **Master rod:** the fork groove is 4.4 wide, so the 4 mm link rods have 0.2 mm clearance each side.
- **Rocker-cover screws:** placed at X ±8 on each cover, which keeps the outer envelope at Ø200.0.
- **Bolt heads:** modelled with a hex socket recess.

A sweep through the full turn in 0.5° steps found no clashes:
- Crank webs to piston skirts: at least 2.7.
- Rods inside the skirt: at least 1.5; rods in the bore below the skirt: at least 2.9.
- Master-rod shank to link rods: at least 15.5.

**Handoff for the builder:**
- Check that SolidWorks is running and the CAD tool answers.
- Build each part in its own subagent, one at a time, given only its spec path. Follow the feature order and check volume and bounding box after each step. Report every EXPECT item as pass or fail with the measured value, and save to the spec's file name.
- Report each deviation. Stop instead of improvising when the tool lacks an operation.
- Then build the assembly and check it against its EXPECT.
- Then run `scripts/make_gif.py radial5-engine-v1.assembly.txt` and report the GIF path, once that script exists.
- Never edit a spec; build the nearest equivalent and list each deviation.
- Stop and report rather than change an interface dimension.
