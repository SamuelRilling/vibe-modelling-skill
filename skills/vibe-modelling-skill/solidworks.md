# Building with `solidworks-hjbaard`

Rules for the agent that builds in SolidWorks, on top of the Handoff in SKILL.md.

## Writing the specs

- `add_mate` takes flat and cylindrical faces, not reference planes: this replaces the role planes SKILL.md allows in MATES and DRIVER. Name a face of a feature on both sides; plane-to-plane becomes `coincident`, or a distance between two flat faces.
- The DRIVER needs a flat face on each of its two parts, parallel to the turning axis. A part made only of round shafts and discs has none: give it one in the first reply (a drive flat, a keyway, a flat side on a web).

## Main session

- Before starting, check that SolidWorks is running and the CAD tool answers: one `get_status`, here only. If SolidWorks is not running, start it and wait until `get_status` answers.
- Hand a part builder only the spec path and the builder rules; hand the assembly builder the assembly spec path and the saved part files. Hold specs and reports only.
- A PASS report is final: act only on a FAIL and do not re-check a passing part.
- When a FAIL can be fixed without changing a value, part or deliverable the user was shown, write the delta spec, build it and report it afterwards. Ask only when one of those would change.

## Builders

- Follow the feature order; check volume and bbox after each step; save to the spec's file name.
- Report each deviation, and stop instead of improvising when the CAD tool lacks an operation.
- Load only the tools you use. No `get_status`. `list_*` only after a failure.
- Send independent calls in one message: inserts, transforms, mates of different instances; `set_material` + `save_part` + `close_part` together.
- Report: `PASS <file>` in one line, or FAIL with each failing EXPECT item and its measured value.
- `add_circular_pattern` takes as its axis the cylindrical face whose bounding-box centre is nearest to (`center_x_mm`, `center_y_mm`) in model X and Y, within 1 mm. Axis along Z: the axis position. Axis along Y: the axis's X, and the Y at mid-height of a cylindrical face on it (a bore from y = −8 to 36 about the origin: 0, 14). Axis along X: the X at mid-length of such a face, and the axis's Y. "No cylindrical face found" means this point is off.

Part builder tools: `new_part,add_plane,add_sketch,extrude_sketch,cut_sketch,add_extruded_profile,add_extruded_profile_on_face,add_extruded_profile_on_plane,add_revolved_profile,add_hole_on_face,cut_profile,cut_profile_on_face,add_boss_on_face,add_circular_pattern,add_linear_pattern,add_mirror,add_fillet,add_chamfer,add_shell,loft_sketches,delete_feature,set_dimension,set_material,get_mass_properties,get_bounding_box,list_features,list_faces,list_edges,save_part,close_part`

Assembly builder tools: `new_assembly,insert_component,set_component_transform,add_mate,delete_mate,set_dimension,check_motion,check_interference,list_components,list_faces,measure_distance,rebuild,set_appearance,get_assembly_bounding_box,save_assembly`

## Assembly and render

- Insert each static part (PLACED) fixed with `set_component_transform`; mates only for the moving chain.
- Set every moving part to its DRIVER 0° pose with `set_component_transform` before the first mate: a mate made from far away can solve to the mirrored side.
- The DRIVER angle mate: `add_mate` refuses 0° and 180°. Create it at 90° and compare the moving origins with EXPECT at 90°; if they are mirrored, delete it and make it again with `flip`. Then `set_dimension` to 0.
- `rebuild` after every move, before `check_interference` or a measurement: a pose that is not rebuilt reports stale clashes.
- If the assembly spec has RENDER, the build ends by rendering it: `scripts/make_gif.py <assembly spec>` (in this folder; `uv run` fetches pywin32 and pillow) reads DRIVER, EXPLODE, COLOURS and RENDER from the spec. Report the GIF's path.
- The assembly builder closes the assembly after `save_assembly`: `make_gif.py` refuses to start while it is open.

## In Claude Code

- Tools load with one `ToolSearch` `select:` (never `max_results` 100), every name prefixed `mcp__solidworks-hjbaard__`, sent in the builder's first message together with the Read of its spec.
- Builders are subagents with `model: sonnet`, run in the foreground, one Agent call per message, no text between them.
