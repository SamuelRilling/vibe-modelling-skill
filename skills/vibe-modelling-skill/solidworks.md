# Building with `solidworks-hjbaard`

Rules for building in SolidWorks, on top of the Handoff in SKILL.md.

## Parts: one Python file each

With SolidWorks the part file replaces the text part spec: the same decisions, written as calls the server runs. It is named `<project>-<part>-v<n>.py`: parameters first, then the server's own tools by name. Calls only record steps and return nothing. `build.py` does `new_part`, `save_part` and `close_part` itself: leave them out. The SLDPRT gets the file's name, next to it. Material is a normal `set_material` call.

```python
from params import link_t, big_r      # params.py next to the file; optional
add_plane(base="top", offset_mm=-link_t / 2, name="Base plane")
add_sketch(plane="Base plane", name="Body sketch", start_mm=[-0.065012, -5.499616], segments=[
    {"arc": [-0.065012, 5.499616], "through": [-big_r, 0]}, {"line": [42.229078, 5.999581]},
    {"arc": [42.229078, -5.999581], "through": [48.3, 0]}, {"line": [-0.065012, -5.499616]}])
extrude_sketch(sketch="Body sketch", depth_mm=link_t, name="Body")
add_hole_on_face(diameter_mm=5.1, face="+y", x_mm=0, y_mm=link_t / 2, z_mm=0, name="Big eye bore")
expect(bodies=1, volume=3192.7)                # a step: may stand anywhere, e.g. before the chamfers
add_chamfer(distance_mm=0.3, edges={"feature": "Body", "min_length_mm": 15}, name="Edges")
set_material(name="AISI 1020")
expect(bodies=1, bbox=((-5.5, 48.3), (-2.8, 2.8), (-6, 6)))
```

- `expect(bodies=, bbox=, volume=)`: `bbox` is `((xmin, xmax), (ymin, ymax), (zmin, zmax))` in absolute model mm, tolerance 0.02 mm; `volume` in mm³, tolerance 0.1 %. Give what you computed (`scripts/geometry.py`); leave out the rest.
- `edges=` of `add_chamfer` and `add_fillet`: the server's strings (`"feature:Body"`, `"+y:outline"`, `"all"`), or one dict or a list of dicts of `list_edges` filters (`feature`, `within_mm`, `min_length_mm`). The script turns them into indices when the step runs; a filter that matches no edge is an error. A full circle has no ends: `within_mm` must be a box that contains the whole circle. Never write an index.
- `params.py`, next to the part files, holds the shared sizes and the mechanism maths. It starts as the check script of the first reply (SKILL.md, Checks): write it there, then the part files import it.
- A sketch's plane is named by role (`"top"`, `"front"`, `"right"`) or an `add_plane` name; points are in the plane's own axes (top: x = model X, y = model −Z). `add_plane` returns its axes.
- `add_circular_pattern` takes as its axis the cylindrical face whose bounding-box centre is nearest to (`center_x_mm`, `center_y_mm`) in model X and Y, within 1 mm. Axis along Z: the axis position. Axis along Y: the axis's X, and the Y at mid-height of a cylindrical face on it (a bore from y = −8 to 36 about the origin: 0, 14). Axis along X: the X at mid-length of such a face, and the axis's Y. "No cylindrical face found" means this point is off.

Signatures (from the server; a required argument has no `=`):

```
add_extruded_profile(points_mm, depth_mm, name='Extrude', corner_radii_mm=None, rotate_deg=0.0, about_mm=None, draft_deg=0.0, merge=True)
add_revolved_profile(profile_mm, angle_deg=360.0, name='Revolve', corner_radii_mm=None, axis_mm=None)
loft_sketches(sketches, name='Loft')
add_plane(base='front', offset_mm=0.0, angle_deg=0.0, about=None, name=None)
add_extruded_profile_on_plane(points_mm, plane, depth_mm, reverse=False, name='Extrude', corner_radii_mm=None, draft_deg=0.0, merge=True)
add_hole_on_face(diameter_mm, face, x_mm, y_mm, z_mm, depth_mm=None, name='Hole', from_edges=False)
add_boss_on_face(diameter_mm, face, x_mm, y_mm, z_mm, height_mm, name='Boss', from_edges=False)
add_extruded_profile_on_face(points_mm, face, depth_mm, name='Boss', corner_radii_mm=None)
cut_profile(points_mm, depth_mm=None, name='Cut', corner_radii_mm=None, rotate_deg=0.0, about_mm=None)
cut_profile_on_face(points_mm, face, depth_mm=None, name='Cut', corner_radii_mm=None)
extrude_sketch(sketch, depth_mm=None, reverse=False, name='Extrude', up_to=None)
add_sketch(plane, start_mm, segments, name=None)
cut_sketch(sketch, depth_mm=None, reverse=False, name='Cut')
add_fillet(radius_mm, edges='all', name='Fillet', radii_at_mm=None, skip_shorter_mm=None, tangent_propagation=False)
add_chamfer(distance_mm, edges='all', name='Chamfer', angle_deg=45.0, from_face=None)
add_linear_pattern(count, spacing_mm, direction='+x', feature_name=None)
add_circular_pattern(count, center_x_mm, center_y_mm, feature_name=None)
add_mirror(plane, offset_mm=0.0, features=None, name='Mirror')
add_shell(thickness_mm, open_face='+z')
set_dimension(dimension_name, value_mm)
delete_feature(name, with_children=False, with_equations=False, dry_run=False)
set_material(name, database='', density_kg_m3=None)
```

`add_revolved_profile`: `profile_mm` is `[[r, y], ...]`, r the distance from the Y axis and y the position along it; the profile is closed for you; points on the axis give a solid. `add_sketch` segments: `{"line": [u, v]}`, `{"arc": [u, v], "through": [u, v]}`, `{"arc": [u, v], "tangent": true}`, `{"spline": [[u, v], ...]}`; end on `start_mm` to close. `add_*_on_face`, `cut_profile_on_face`: `face` is a direction (`"+y"`) and the 3D point lies on the face facing that way. `add_chamfer`/`add_fillet` `name` is the feature name. `add_shell` before cutting openings.

## Main session

- The main session writes the part files and runs the build; no subagent does. Send every part file, `params.py` and the command in one message: `uv run <skill folder>/scripts/build.py <part files...>`, in the foreground with the tool's longest timeout. A timeout leaves the PASSed parts saved: run the same command again and it builds the rest.
- SolidWorks must be running. If the report says `No running SolidWorks`, start it, wait until it answers, and run again.
- Before building, the script checks every call of every file against the tool list the server reports, builds nothing, and returns all mistakes of all files at once, each with the right signature. Fix them all in one message.
- `PASS <file>` is final. A `FAIL` gives the step, the server's error or the measured value, the volume after each step, and the part's cylinders and flat faces: fix from that report, in one message for all failed files, and run again. A rerun builds only the parts whose file or `params.py` is newer than their SLDPRT.
- Look at the parts picture once, `parts.png` next to the first part file: a hole or detail in the wrong place passes every EXPECT. For an assembly, look at it together with the stills (below).
- When a FAIL can be fixed without changing a value, part or deliverable the user was shown, fix the file, build and report it afterwards. Ask only when one of those would change.

## Writing the specs

- `add_mate` takes flat and cylindrical faces, not reference planes: this replaces the role planes SKILL.md allows in MATES and DRIVER. Name a face of a feature on both sides; plane-to-plane becomes `coincident`, or a distance between two flat faces.
- The DRIVER needs a flat face on each of its two parts, parallel to the turning axis. A part made only of round shafts and discs has none: give it one in the first reply (a drive flat, a keyway, a flat side on a web).

## Assembly builder

- Hand the assembly builder the assembly spec path and the saved part files. Hold specs and reports only.
- Report each deviation, and stop instead of improvising when the CAD tool lacks an operation.
- Load only the tools you use. No `get_status`. `list_*` only after a failure.
- Send independent calls in one message: inserts, transforms, mates of different instances.
- Report: `PASS <file>` in one line, or FAIL with each failing EXPECT item and its measured value.

Assembly builder tools: `new_assembly,insert_component,set_component_transform,add_mate,delete_mate,set_dimension,check_motion,check_interference,list_components,list_faces,measure_distance,rebuild,set_appearance,get_assembly_bounding_box,save_assembly`

## Assembly and render

- Insert each static part (PLACED) fixed with `set_component_transform`; mates only for the moving chain.
- Set every moving part to its DRIVER 0° pose with `set_component_transform` before the first mate: a mate made from far away can solve to the mirrored side.
- The DRIVER angle mate: `add_mate` refuses 0° and 180°. Create it at 90° and compare the moving origins with EXPECT at 90°; if they are mirrored, delete it and make it again with `flip`. Then `set_dimension` to 0.
- `rebuild` after every move, before `check_interference` or a measurement: a pose that is not rebuilt reports stale clashes.
- If the assembly spec has RENDER, the build ends by rendering it: `scripts/make_gif.py <assembly spec>` (in this folder; `uv run` fetches pywin32 and pillow) reads DRIVER, EXPLODE, COLOURS and RENDER from the spec. Report the GIF's path.
- Before the long render, `scripts/make_gif.py --stills <assembly spec>` makes one PNG with the start pose, a quarter turn and the fully exploded model side by side, and no GIF. Look at it once: fix the explode in the spec before rendering.
- The assembly builder closes the assembly after `save_assembly`: `make_gif.py` refuses to start while it is open.

## In Claude Code

- Tools load with one `ToolSearch` `select:` (never `max_results` 100), every name prefixed `mcp__solidworks-hjbaard__`. `build.py` needs no loaded tools.
- The assembly builder is a subagent with `model: sonnet`, run in the foreground.
