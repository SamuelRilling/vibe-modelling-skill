# Building with `solidworks-hjbaard`

Rules for building in SolidWorks, on top of the Handoff in SKILL.md.

## Parts: one Python file each

With SolidWorks the part file replaces the text part spec: the same decisions, written as calls the server runs. It is named `<project>-<part>-v<n>.py`: parameters first, then the server's own tools by name. Calls only record steps and return nothing. `build.py` does `new_part`, `save_part` and `close_part` itself: leave them out. The SLDPRT gets the file's name, next to it. Material is a normal `set_material` call.

Material names in SolidWorks 2020's database (English names work on any language; others such as `AISI 4140` do not exist):

- Steel: `AISI 1020`, `AISI 1045 Steel, cold drawn`, `AISI 4130 Steel, normalized at 870C`, `AISI 4340 Steel, normalized`, `AISI 304`, `AISI Type 316L stainless steel`, `AISI Type A2 Tool Steel`, `Alloy Steel`, `Plain Carbon Steel`, `Cast Carbon Steel`, `Gray Cast Iron`
- Aluminium: `1060 Alloy`, `2024-T4`, `6061 Alloy`, `6061-T6 (SS)`, `6063-T6`, `7075-T6 (SN)`, `201.0-T6 Insulated Mold Casting (SS)`
- Brass and bronze: `Brass`, `Free-Cutting Brass, UNS C36000`, `Aluminum Bronze`, `Manganese Bronze`, `Tin Bearing Bronze`, `Commercial Bronze, UNS C22000 (90-10 Bronze)`

```python
from params import link_t, big_r      # params.py next to the file; optional
add_plane(base="top", offset_mm=-link_t / 2, name="Base plane")
add_sketch(plane="Base plane", name="Body sketch", start_mm=[-0.065012, -5.499616], segments=[
    {"arc": [-0.065012, 5.499616], "through": [-big_r, 0]}, {"line": [42.229078, 5.999581]},
    {"arc": [42.229078, -5.999581], "through": [48.3, 0]}, {"line": [-0.065012, -5.499616]}])
extrude_sketch(sketch="Body sketch", depth_mm=link_t, name="Body")
add_hole_on_face(diameter_mm=5.1, face="+y", x_mm=0, y_mm=link_t / 2, z_mm=0, name="Big eye bore")
expect(bodies=1, volume=3192.7)                # before the chamfers: this is where it can be computed
add_chamfer(distance_mm=0.3, edges={"feature": "Body", "min_length_mm": 15}, name="Edges")
set_material(name="AISI 1020")
expect(bodies=1, bbox=((-5.5, 48.3), (-2.8, 2.8), (-6, 6)))
```

- `expect(bodies=, bbox=, volume=)`: `bbox` is `((xmin, xmax), (ymin, ymax), (zmin, zmax))` in absolute model mm, tolerance 0.02 mm; `volume` in mm³, tolerance 0.1 %. Give what you computed (`scripts/geometry.py`); leave out the rest. The volume check always stands before the chamfers and fillets, even when they come early.
- `params.py`, next to the part files, holds the shared sizes and the mechanism maths. It starts as the check script of the first reply (SKILL.md, Checks): write it there, then the part files import it.
- `INTERFACES = ["bore_d", ...]` in `params.py` lists the names of the reply's Interfaces line. They become global variables of the assembly. A size a part makes from them, such as `bore_d / 2` in a 2D profile point or a `*_mm` argument (or `piston_d = bore_d - 0.2` in params.py), is driven by an assembly equation. The user changes `bore_d` once in the assembly's equations, and every part follows. Write sizes as arithmetic on the names; `round()`, `math.*` and 3D face points give plain numbers.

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

Arguments:

- **Directions.** `front` faces +Z, `top` +Y, `right` +X; `add_plane` needs an offset or an angle (negative moves back); on the role plane itself, name the role. An extrude goes along its plane's normal, `reverse=True` the other way. `cut_sketch` goes against the normal, so from a plane behind or below the part it needs `reverse=True`; without `depth_mm` it cuts through all.
- **Sketches.** `plane` is `"front"`, `"top"`, `"right"` or an `add_plane` name; points are [u, v] in the plane's own axes: front (X, Y), top (X, −Z), right (−Z, Y); a plane offset from one keeps its axes. Segments: `{"line": [u, v]}`, `{"arc": [u, v], "through": [u, v]}`, `{"arc": [u, v], "tangent": true}`, `{"spline": [[u, v], ...]}`; each runs on from the last, end on `start_mm` to close. A circle is two arcs.
- **Profiles without a sketch.** `add_extruded_profile` draws [x, y] on the front plane and goes +Z; `cut_profile` cuts from the +Z face. `add_revolved_profile` takes [[r, y], ...]: r the distance from the Y axis, y the position along it; closed for you, points on the axis give a solid.
- **On a face.** `face` is the direction it faces (`"+y"`), and the 3D point or points in model mm lie on it: a pocket floor or a step works too. Holes and cuts go into the material, bosses out of it; a hole or cut without `depth_mm` goes through all.
- **Edges** of `add_chamfer` and `add_fillet`: `"all"`; `"x"`, `"y"` or `"z"`, the edges parallel to that axis; `"+y:outline"`, the outer edges of the face on that side, without its holes; `"feature:Body"`, every edge of that feature's faces; or one dict or a list of dicts of `list_edges` filters: `feature`, `min_length_mm`, `within_mm` (`[[x1, y1, z1], [x2, y2, z2]]`, both ends of the edge inside; for a full circle a box around the whole circle). The script turns filters into indices when the step runs; one that matches no edge is an error. Never write an index.
- **Patterns** repeat the last feature unless `feature_name` names one. `add_circular_pattern` takes as its axis the cylindrical face whose bounding-box centre is nearest to (`center_x_mm`, `center_y_mm`) in model X and Y, within 1 mm. Axis along Z: the axis position. Axis along Y: the axis's X, and the Y at mid-height of a cylindrical face on it (a bore from y = −8 to 36 about the origin: 0, 14). Axis along X: the X at mid-length of such a face, and the axis's Y. "No cylindrical face found" means this point is off.
- `add_shell` comes before the cuts that make openings.

## Extras

Full mode's menu (SKILL.md, Modes): each off unless the user switches it on.

- **GIF + stills**: RENDER and COLOURS lines in the assembly spec; `make_gif.py` renders (Render below).
- **STEP / STL per part**: `export(path="<part file name>.step")` (or `.stl`) in the part file.
- **2D drawing PDF per part**: `make_drawing(path="<part file name>.pdf")` in the part file: front, top, right and isometric views with the part's dimensions.
- **Design notes**: a `# why` comment on each value in `params.py` and on each step of a part file.

`export` and `make_drawing` run after the part is saved, relative paths from the part file's folder. One that fails is a FAIL line; the SLDPRT stays.

## Assembly: the text spec

The assembly spec stays text (`build-spec.md`), named `<project>-<name>-v<n>.assembly.txt`, in the folder of the part files. A short script writes it: it imports `params.py`, computes every pose, EXPECT origin and explode distance, and loops over repeated instances and mates. Never retype a number or a repeated line.

- PLACED turns a part from its own axes to its pose, about the assembly's X, then Y, then Z. A turned part (axis +Y) whose axis lies along +Z: (90, 0, 0); if its +X must also point up: (90, 0, 90).
- MATES and DRIVER use axes, role planes and named faces. Mate role planes where you can: they need no feature, so no part gets a flat just to be driven. Leave out a distance that other mates already fix: SolidWorks refuses it as over-defined.
- An axis is found by position: the two cylindrical faces that share an axis at the poses. Its name counts when more than one pair does. A face is `<feature> <front / back / top / bottom / left / right> face`, in the part's own directions, on a feature of that part file; a flat face shared by merged features belongs to each of them.
- DRIVER is `angle <instance>.<plane> to <instance>.<plane>`, two planes that are parallel at 0° and hold the turning axis. Write its sense as `positive = clockwise seen from the front` (or `counter-clockwise`; back, top, ...). Give EXPECT the origin of an instance whose path is not the same both ways, when there is one.
- List the ground part first in COMPONENTS.
- A bought part needs its own model in the folder, named by its designation: `608-2RS.SLDPRT`.

## Build

- The main session writes the files and runs the build; no subagent does. Send every part file, `params.py`, the script that writes the assembly spec and the command in one message: `uv run <skill folder>/scripts/build.py <part files...> <assembly spec>`. It builds the parts that changed, then the assembly, checks both, and with RENDER makes the stills. With the assembly spec alone it uses the SLDPRTs next to it.
- A part takes 10 to 20 s, a 46-component assembly about 2 minutes, its stills as long again. Start a build of more than a few parts once, in the background, and wait for its notice: never sleep, poll or start it again. After a timeout, run the same command: PASSed parts are kept, and the report names a file that was left open.
- SolidWorks must be running. If the report says `No running SolidWorks`, start it, wait until it answers, and run again.
- Before building, the script checks every call of every file and every line of the spec, builds nothing when one is wrong, and returns all mistakes at once. Fix them all in one message.
- `PASS <file>` is final. A part's `FAIL` gives the step, the server's error or the measured value, the volume after each step, and the part's cylinders and flat faces. The assembly's gives every mate that does not hold at the poses and by how much, or the mate that failed, or every clash and wrong origin with its angle. Fix from that report, in one message for all failed files, and run again. A failed assembly is not saved.
- `KEPT <file>`: it was changed in SolidWorks after the build, or the script did not save it. It is left alone; tell the user, and raise the version to build a new one.
- Look at the pictures once, in one message: `parts.png` next to the part files (a hole or detail in the wrong place passes every EXPECT) and `<gif name>-stills.png` (start, quarter turn, fully exploded).
- When a FAIL can be fixed without changing a value, part or deliverable the user was shown, fix the file, build and report it afterwards. Ask only when one of those would change.

## Render

When the assembly spec has RENDER, the build ends with the GIF: once the stills look right, run `uv run <skill folder>/scripts/make_gif.py <assembly spec>` in the background and wait for its notice. It reads DRIVER, EXPLODE, COLOURS and RENDER from the spec. Report the GIF's path. A change to only those render lines needs no new build; `make_gif.py --stills <assembly spec>` shows it. Neither starts while the assembly is open in SolidWorks. Render settings come only from the RENDER line: no wrapper scripts, no patched constants of `make_gif.py` (e.g. a higher capture dpi).
