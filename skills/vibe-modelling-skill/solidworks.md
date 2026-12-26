# Building in SolidWorks with `solidworks-mcp`

One command builds and checks everything: `scripts/build.py` starts the `solidworks-mcp` server itself, builds each part from a Python file, mates the assembly from a text spec and makes the GIF. You need the server on PATH, `uv`, and SolidWorks running by the time you build. The agent itself needs no connection to the server.

**Run the scripts, don't read them.** Every line and argument they take is in this file, and they check all of it before building anything.

`example/` is a complete worked example, a hinge with a knob: sizes and `INTERFACES` (`params.py`), four part files, and the script that writes the assembly spec (`make_assembly.py`). Read it before you write your first files. In a copy of that folder it builds with:

```
python make_assembly.py
uv run <skill folder>/scripts/build.py hinge-base-v1.py hinge-pin-v1.py hinge-flap-v1.py hinge-knob-v1.py hinge-assembly-v1.assembly.txt
```

## Parts: one Python file each

A part file holds the same decisions as a feature list, written as calls to the server's own tools by name; no import is needed for them. It is named `<project>-<part>-v<n>.py`. Calls only record steps and return nothing. `build.py` does `new_part`, `save_part` and `close_part` itself: leave them out. The SLDPRT gets the file's name, next to it. Every part ends with a `set_material` and an `expect`.

Material names in SolidWorks 2020's database (English names work on any language; others such as `AISI 4140` do not exist):

- Steel: `AISI 1020`, `AISI 1045 Steel, cold drawn`, `AISI 4130 Steel, normalized at 870C`, `AISI 4340 Steel, normalized`, `AISI 304`, `AISI Type 316L stainless steel`, `AISI Type A2 Tool Steel`, `Alloy Steel`, `Plain Carbon Steel`, `Cast Carbon Steel`, `Gray Cast Iron`
- Aluminium: `1060 Alloy`, `2024-T4`, `6061 Alloy`, `6061-T6 (SS)`, `6063-T6`, `7075-T6 (SN)`, `201.0-T6 Insulated Mold Casting (SS)`
- Brass and bronze: `Brass`, `Free-Cutting Brass, UNS C36000`, `Aluminum Bronze`, `Manganese Bronze`, `Tin Bearing Bronze`, `Commercial Bronze, UNS C22000 (90-10 Bronze)`

```python
from params import link_t, big_r      # params.py next to the file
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

- `expect(bodies=, bbox=, volume=)`: `bbox` is `((xmin, xmax), (ymin, ymax), (zmin, zmax))` in absolute model mm, tolerance 0.02 mm; `volume` in mm³, tolerance 0.1 %. Give what you computed (`scripts/geometry.py`); leave out the rest. The volume check stands before the first chamfer or fillet; when one has to come early (SKILL.md puts them last), the check comes earlier too.
- `params.py`, next to the part files, holds the shared sizes and the mechanism maths. It starts as the check script of the first reply (SKILL.md, Checks): the part files and `make_assembly.py` import it.
- `INTERFACES = ["bore_d", ...]` in `params.py` lists the names of the reply's Interfaces line that are sizes of parts. They become global variables of the assembly. A size a part makes from them, such as `bore_d / 2` in a 2D profile point or a `*_mm` argument (or `piston_d = bore_d - 0.2` in params.py), is driven by an assembly equation. The user changes `bore_d` once in the assembly's equations, and every part follows. Write sizes as arithmetic on the names; Not driven, only plain numbers: `round()`, `math.*`, the 3D points of the `..._on_face` tools and the points of `add_sketch`. After a change of such a size, edit `params.py` and build again.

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
- **`corner_radii_mm`** rounds a profile's corners: one number for all, or a list with one per point in the same order, 0 for a sharp one.
- **On a face.** `face` is the direction it faces (`"+y"`), and the 3D point or points in model mm lie on it: a pocket floor or a step works too. Holes and cuts go into the material, bosses out of it; a hole or cut without `depth_mm` goes through all.
- **Edges** of `add_chamfer` and `add_fillet`: `"all"`; `"x"`, `"y"` or `"z"`, the edges parallel to that axis; `"+y:outline"`, the outer edges of the face on that side, without its holes; `"feature:Body"`, every edge of that feature's faces; or one dict or a list of dicts of `list_edges` filters: `feature`, `min_length_mm`, `within_mm` (`[[x1, y1, z1], [x2, y2, z2]]`, both ends of the edge inside; for a full circle a box around the whole circle). One vertical corner edge at (30, 10) of a plate from y = 0 to 6: `{"within_mm": [[29, -1, 9], [31, 7, 11]]}`. The script turns filters into indices when the step runs; one that matches no edge is an error. Never write an index.
- **Patterns** repeat the last feature unless `feature_name` names one. `add_circular_pattern` takes as its axis the cylindrical face whose bounding-box centre is nearest to (`center_x_mm`, `center_y_mm`) in model X and Y, within 1 mm. Axis along Z: the axis position. Axis along Y: the axis's X, and the Y at mid-height of a cylindrical face on it (a bore from y = −8 to 36 about the origin: 0, 14). Axis along X: the X at mid-length of such a face, and the axis's Y. "No cylindrical face found" means this point is off.
- `add_shell` comes before the cuts that make openings.

## Extras

Full mode's menu (SKILL.md, Modes): each off unless the user switches it on.

- **GIF + stills**: COLOURS and RENDER lines in the assembly spec; the build makes both. Propose no other renderer or install.
- **STEP / STL per part**: `export(path="<part file name>.step")` (or `.stl`) in the part file.
- **2D drawing PDF per part**: `make_drawing(path="<part file name>.pdf")` in the part file: front, top, right and isometric views with the part's dimensions.
- **Design notes**: a `# why` comment on each value in `params.py` and on each step of a part file.

`export` and `make_drawing` run after the part is saved, relative paths from the part file's folder. One that fails is a FAIL line; the SLDPRT stays.

## Assembly: one text spec

Named `<project>-<name>-v<n>.assembly.txt`, in the folder of the part files. Write it with a short script, as `example/make_assembly.py` does: import `params.py`, compute every pose, EXPECT position and explode distance, loop over repeated instances and mates. Never retype a number. These lines and no others; headers start at the margin, the lines under them are indented:

```
ASSEMBLY: <name> v<n> · ground <instance> · units mm · file <project>-<name>-v<n>
COMPONENTS:
  <instance> = <part> v<n>
  <instance> = <designation>, bought
MATES:
  <instance>.<reference> <concentric | coincident | distance <mm> | parallel> <instance>.<reference> [· aligned | · anti-aligned]
PLACED:
  <instance> · at (<x>, <y>, <z>) mm [· rotated (<rx>, <ry>, <rz>)°]
MOVES: <instance>, <instance>, ... | none
DRIVER: angle <instance>.<plane> to <instance>.<plane> · 0° = <pose> · positive = <clockwise | counter-clockwise> seen from the <side> | none
EXPLODE:
  <step>. <instance> · <direction> · <mm>
COLOURS:
  <part> = #<rrggbb> [· see-through]
RENDER: <file>.gif [· view <isometric | front | top | right | from (x, y, z)> [to <isometric | front | top | right | (x, y, z)>]] [· turn <degrees>°]
EXPECT: <n> components · <n> mates · no interference at DRIVER <a>/<b>/...° · <instance> origin at (<x>, <y>, <z>) / (...) / ...
```

**ASSEMBLY, COMPONENTS.** The ground part is fixed with its origin at the assembly's; list it first. Instance names are short roles of letters, digits, `-` and `_`; identical parts are one instance each (`rod1 = rod v1`, `rod2 = rod v1`). `<part> v<n>` is the file `<project>-<part>-v<n>`, with the project of the ASSEMBLY line's `file`. A bought part needs its own model in the folder, named by its designation: `608-2RS.SLDPRT`.

**PLACED: poses.** One line for every instance except the ground part: where it stands with the DRIVER at 0°, computed, to 6 decimals. `at` is the position of the part's origin. `rotated` turns the part from its own axes about the assembly's fixed X, then Y, then Z axis, right-handed: `p_assembly = Rz · Ry · Rx · p_part + at`. A turned part (axis +Y) whose axis lies along +Z: (90, 0, 0); if its +X must also point up: (90, 0, 90).

**MOVES.** Every instance that moves, also those that only follow; `none` for a static assembly. All others are fixed at their pose. Each moving instance needs a mate, and a mate between two that don't move is an error, so parts that only sit there get no mates. The mates must leave no freedom but the DRIVER's: a part that rides on another also needs something that stops it turning on its own axis (the example's knob: `parallel`).

**MATES.** Every mate must already hold at the poses within 0.01 mm. The build measures that before it mates anything, and no mate may move a part off its pose. A reference is one of:
- `front plane`, `top plane`, `right plane`: the part's own role planes. Use them where you can: they need no feature, so no part gets a flat just to be mated.
- `<feature> axis`: a cylinder's axis. **It is found by position, not by name:** of all cylindrical faces of the two parts, the pair that fits the mate at the poses. The name decides only when more than one pair fits, so a mate that is `off by ... mm` means a wrong pose or position, not a wrong name.
- `<feature> <front | back | top | bottom | left | right> face`, or `<side> face of <feature>`: a flat face, by the feature's `name=` in the part file and the side it faces in the part's own directions. A face shared by merged features belongs to each of them.
- **Pattern copies** have no names of their own: write the axis as `<feature> #<k> axis` (`peg3.Peg body axis concentric wheel.Peg hole #3 axis`). The number is for the reader, the pose picks the copy. For a flat face use the seed's, or a role plane.

`concentric` takes two axes; `coincident`, `distance` and `parallel` take any two references. A distance is a plain number (`a.top plane distance 16 b.front plane`) without a sign: the poses give the side. Leave out a mate that repeats what others already fix: SolidWorks refuses it as over-defined. `aligned` / `anti-aligned` only makes the build check which way two flat faces' normals point.

**DRIVER.** The one angle that drives the motion, between two role planes (or flat faces) that are parallel at 0° and hold the turning axis; one belongs to a part in MOVES. The side is front, back, top, bottom, left or right. It counts as a mate in EXPECT and is not repeated under MATES. `none` for a static assembly.

**EXPLODE.** Optional. Lines with the same step number move together, steps run in number order; an instance may have several lines, and its moves add up. Take the parts apart in reverse assembly order: every instance except the ground part moves, leaves the way it would be taken out and ends in the open, not inside or behind another. The direction is in the assembly's axes at DRIVER 0°: `up`, `down`, `front`, `back`, `left`, `right`, or signed (`+Y` = up, `+Z` = front, `+X` = right). For a part on an oblique axis it is `outward along <instance>.<feature> axis`: along that cylinder, away from the assembly origin. There the feature's name does count, exactly as in the part file and without `#<k>`; name the moving part's own body.

**COLOURS and RENDER.** Both or neither, when the user wants a GIF, animation or render.
- COLOURS has one line per part in COMPONENTS, bought ones too, by its name without the version. Use the colours of the real materials; a deep, unsaturated accent only where moving parts would otherwise blend together.
- `see-through` goes on **every fixed part between the camera and a moving one**, covers, guards and tubes included; one that hides none of the motion, like a pointer or a hub cap, stays solid. It applies only during the motion.
- The file is `<project>-<name>-v<n>.gif`.
- `view` is where the camera looks from: `isometric` (default), `front`, `top`, `right` or `from (x, y, z)` in model axes. Choose the side the motion reads best from; a second direction after `to`, without another `from`, is for the exploded view, with no explode line pointing at the camera: `view from (0.4, 0.3, 1) to (1, 0.6, 0.8)`.
- `turn` is how far the DRIVER goes, in its positive sense: 360° by default; less goes there and back.
- The renderer sets size, frames and times; such fields in older specs are ignored.

**EXPECT.** The counts, `no interference at DRIVER` with angles that cover the real travel (a full turn: 0/90/180/270°; a hinge: its own range), and the origin of a moving instance at each of those angles, to 3 decimals or more. Choose one whose origin moves, and whose path is not the same both ways when there is one: it also proves the turning sense. If every origin stays put, leave it out. Static: `no interference as placed`. Any overlap is a FAIL, so parts pressed into each other get the same nominal size. Anything else you write here is reported as not checked.

## Build

- Write every part file, `params.py`, the script that writes the assembly spec, and run it and the build in one message: `uv run <skill folder>/scripts/build.py <part files...> <assembly spec>`. It builds the parts that changed, then the assembly, checks both, and with RENDER makes the GIF. With the assembly spec alone it uses the SLDPRTs next to it.
- One agent writes the files and runs the build; don't split it over several.
- A part takes 15 to 70 s, an assembly 0.5 to 2 minutes, its GIF 1.5 to 5 more: ten parts with a GIF, about 13 minutes. Start the build once, in the background if you can, and wait for it to end; if your wait has a shorter limit, wait again, and don't start a second build. After a timeout, run the same command: PASSed parts are kept, and the report names a file that was left open.
- If the report says `No running SolidWorks`, start it, wait until it answers, and run again.
- A `DRY` line is a mistake found before building; nothing was built. All mistakes of all files come at once: fix them all in one message.
- `PASS <file>` is final. A part's `FAIL` gives the step, the server's error or the measured value, the volume after each step, and the part's cylinders and flat faces. The assembly's gives every mate that does not hold at the poses and by how much, or the mate that failed, or every clash and wrong origin with its angle. Fix from that report, in one message for all failed files, and run again. A failed assembly is not saved.
- `KEPT <file>`: it was changed in SolidWorks after the build, or the script did not save it. It is left alone; tell the user, and raise the version to build a new one.
- Look at the pictures once, in one message: `parts.png` next to the part files (a hole or detail in the wrong place passes every EXPECT) and `<gif name>-stills.png`, the one picture of the GIF to look at (start, a quarter of the motion, fully exploded). Report the GIF's path.
- When a FAIL can be fixed without changing a value, part or deliverable the user was shown, fix the file, build and report it afterwards. Ask only when one of those would change.
- A change after a build: edit `params.py`, the part files or the assembly script and run the same command; it rebuilds what changed (a change in `params.py` rebuilds every part). Raise the version of the files instead when the old ones should stay.
- A change to only EXPLODE, COLOURS or RENDER needs no build: run `uv run <skill folder>/scripts/make_gif.py <assembly spec>` alone, with the assembly closed in SolidWorks. No wrapper scripts, no patched constants.
