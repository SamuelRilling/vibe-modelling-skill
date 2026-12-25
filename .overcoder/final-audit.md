# Final audit, 2026-12-25 (seat #9): evidence for the one final change

Measured on SolidWorks 2020 SP0 with copies of proof run 3's files. Nothing in the skill changed yet. Prototypes (temporary): scratchpad `colour4.py`, `insert3.py`, `pres2.py`, `auto.py`.

## Proven causes and fixes
| Fault | Cause | Fix, tested |
|---|---|---|
| "cannot colour" stops the GIF | Materials with a bumpy look (201.0 casting, Gray Cast Iron, Ductile Iron, ABS): the first component colour write only creates the override, in white; 4 of 23 materials | write it twice: 23 of 23 right, picture checked |
| barrels dragged (runs 2 and 3) | every mated instance is inserted free; `static_but_mated` misses a static part mated only to a moving one | only listed instances move, the rest fixed at their pose: the same piston-to-barrel mates went from 37 FAIL lines to PASS |
| misleading insert error | a file of the same name open from another folder: AddComponent5 returns None | check open documents by file name before building |
| unknown material found only at build | dry pass does not know the names | check against the server's `material_ids.json` in the dry pass |

## Time
| Step | Now | Tested alternative |
|---|---|---|
| insert 40 parts at their poses | 59 s (one server call each + a transform) | `AddComponents3`, one call: 1.3 s, poses exact |
| DRIVER to an angle | 3.4 s (server set_dimension) | rebuild after setting the dimension directly, as make_gif does: 0.85 s |
| 25 mates | 36 s | not tested |
| whole assembly | 148 s | - |
| explode frame | explode steps (0.4–0.65 s per step) + rebuild | `EnablePresentation` + `PresentationTransform` (added to the pose, so a plain shift; set identity on all first): 0.07 s per moved part, picture 0.3 s; replaces add_explode_view, show_exploded, axis_steps, select |
| parts | 26–30 s each including start | run 3's 11 min (crank-front 4 min) did not reproduce: 30 s here |

## Prototyped, needs finishing
- See-through chosen by measuring: hide the static parts, show one part type at a time, count the moving parts' pixels it covers. Run 3: barrel 46 %, front cover 38 %, tubes 16 %, crankcase 5 %, head 4 %, rear cover and plug 0. 32 s, mostly the slow pixel count. Only at 0° and one view.
- Explode distance from the parts' own boxes, innermost first: close to the agent's numbers, nothing overlaps, but gaps too tight and the plug got 0: needs a minimum.

## Ponytail
- delete: text part spec + DELTA format, their lint and examples (no run used them with SolidWorks). [SKILL.md, build-spec.md, lint_spec.py, examples/]
- delete: second copy of the assembly template and rules. [SKILL.md or build-spec.md]
- delete: "For builder authors" (one subagent per part contradicts solidworks.md; links to files that are not shipped). [build-spec.md]
- native: SolidWorks explode steps -> PresentationTransform. [make_gif.py]
- native: per-part insert + transform -> AddComponents3. [assembly.py]
- delete: `static_but_mated`, FREE (prose, read by nothing), OLD_RENDER_FIELD. [mates.py, lint_spec.py]
- delete: old investigations, test-run binaries, old showcase build files (docs 3.9 MB, showcase 17 MB). [docs/, showcase/]
net: about -500 lines, -0 deps (estimate).
