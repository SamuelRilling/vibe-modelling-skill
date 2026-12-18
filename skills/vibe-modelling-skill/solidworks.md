# Building with `solidworks-hjbaard`

Rules for the agent that builds in SolidWorks, on top of the Handoff in SKILL.md.

## Main session

- Before starting, check that SolidWorks is running and the CAD tool answers: one `get_status`, here only.
- Hand a part builder only the spec path and the builder rules; hand the assembly builder the assembly spec path and the saved part files. Hold specs and reports only.
- A PASS report is final: act only on a FAIL and do not re-check a passing part.

## Builders

- Follow the feature order; check volume and bbox after each step; save to the spec's file name.
- Report each deviation, and stop instead of improvising when the CAD tool lacks an operation.
- Load only the tools you use. No `get_status`. `list_*` only after a failure.
- Send independent calls in one message: inserts, transforms, mates of different instances; `set_material` + `save_part` + `close_part` together.
- Report: `PASS <file>` in one line, or FAIL with each failing EXPECT item and its measured value.
- `add_circular_pattern` about an axis other than Z needs the pattern centre: pass `center_x_mm` and `center_y_mm` (the axis's position in the sketch plane); without them it fails with "No cylindrical face found".

Part builder tools: `new_part,add_plane,add_sketch,extrude_sketch,cut_sketch,add_extruded_profile,add_extruded_profile_on_face,add_extruded_profile_on_plane,add_revolved_profile,add_hole_on_face,cut_profile,cut_profile_on_face,add_boss_on_face,add_circular_pattern,add_linear_pattern,add_mirror,add_fillet,add_chamfer,add_shell,loft_sketches,delete_feature,set_dimension,set_material,get_mass_properties,get_bounding_box,list_features,list_faces,list_edges,save_part,close_part`

Assembly builder tools: `new_assembly,insert_component,set_component_transform,add_mate,delete_mate,set_dimension,check_motion,check_interference,list_components,list_faces,measure_distance,rebuild,set_appearance,get_assembly_bounding_box,save_assembly`

## Assembly and render

- Insert each static part (PLACED) fixed with `set_component_transform`; mates only for the moving chain.
- If the assembly spec has RENDER, the build ends by rendering it: `scripts/make_gif.py <assembly spec>` (in this folder; `uv run` fetches pywin32 and pillow) reads DRIVER, EXPLODE, COLOURS and RENDER from the spec. Report the GIF's path.
- The assembly builder closes the assembly after `save_assembly`: `make_gif.py` refuses to start while it is open.

## In Claude Code

- Tools load with one `ToolSearch` `select:` (never `max_results` 100), every name prefixed `mcp__solidworks-hjbaard__`, sent in the builder's first message together with the Read of its spec.
- Builders are subagents with `model: sonnet`, run in the foreground, one Agent call per message, no text between them.
