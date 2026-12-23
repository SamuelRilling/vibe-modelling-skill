# Build spec format

**In short:** the build spec is the plain-text handoff from the skill to whatever builds the part: a CAD agent, an MCP server, or a person. It is a header block (part, orientation, origin, parameters), a numbered feature list where every feature states what, size, where and how far, and an EXPECT line the builder checks its result against. After a change, a short delta spec says what to edit. It doesn't depend on any one CAD program.

Examples: [motor-plate-v1](../../examples/motor-plate-v1.txt), [bushing-v1](../../examples/bushing-v1.txt), [motor-plate-v2 delta](../../examples/motor-plate-v2.delta.txt). Check a spec with `python skills/vibe-modelling-skill/scripts/lint_spec.py <file>`.

## Why this shape

- **Not prose:** "a plate with a few holes near the corners" has many valid readings. The builder would have to guess.
- **Not code:** a SolidWorks macro or an Onshape FeatureScript ties the spec to one program and hides intent behind API calls.
- **Not bare coordinates:** "hole at (42, 22)" builds once, but the model loses why it is there, so changing the plate width breaks it.
- **A structured feature list** sits between them: exact enough to build without guessing, readable by a person, and portable. Research on text-to-CAD points the same way: an intermediate representation with named features and relations beats raw code, and selecting geometry by index is the most fragile part ([prompt-research.md](prompt-research.md)).

## Full spec

```
PART: <name> v<n> · <material>, <process> · units mm · file <project>-<name>-v<n>
ORIENTATION: up = <what up means for this part>; front = <which side faces front>
DATUM: origin <where, relative to the interface>; <symmetry>
PARAMETERS: <name>=<value or relation> ...

1. <Name>: <operation and size> · <where> · <how far>
2. ...

EXPECT: <bbox sizes (absolute coordinates)> · <hole / feature counts> · <key dimensions> · volume <n> mm³
```

### Header lines

| Line | Required content | Notes |
|---|---|---|
| `PART` | name, version right after it (`motor-plate v1`), material and process, `units mm` | file name follows `<project>-<part>-v<n>` |
| `ORIENTATION` | what "up" and "front" mean physically | up = top-plane normal, see [conventions](conventions.md#1-orientation) |
| `DATUM` | where the origin is and why, symmetry planes | origin on the mating interface, see [conventions](conventions.md#2-origin) |
| `PARAMETERS` | `name=value` pairs, separated by spaces | values may be relations (`hx=L/2−inset`); annotations in brackets after a value are allowed (`hole_d=5.5 (M5)`) |
| `EXPECT` | what the builder can measure | required: bounding box sizes (width × height × depth, height along up) and absolute coordinates from the origin (`Y −40..106`), counts, volume in mm³ only where `geometry.py` computes it, otherwise omitted; plus key sizes. Feature count is information: a builder reports a different count with its mapping, never as a FAIL; the gate is bodies, bbox with coordinates, hole count, and volume when given |

### Feature lines

`<n>. <Name>: <slot> · <slot> · <slot>`, numbered from 1, in build order. Slots are separated by ` · ` (a middle dot with spaces). Lines indented below a feature continue it.

The four slots:

| Slot | Says | Examples |
|---|---|---|
| **what** + **size** | operation and its size | `extrude`, `cut Ø bore_d`, `hole Ø hole_d`, `revolve 360°`, `fillet R r`, `chamfer ch × 45°` |
| **where** | the sketch plane or face, and the position from a datum or another feature | `sketch on top plane: rectangle L × W centered on origin`, `on top face of Base`, `concentric with origin`, `4×, centers at (±hx, ±hy)` |
| **how far** | end condition and direction | `blind T, upward`, `through all`, `up to top face of Body` |

Fillets and chamfers have no "how far": `what · which edges` is complete.

### Rules

- **Names by role:** every feature gets a name that says what it is for (`Mount holes`, `Bearing seat`). Later steps and deltas refer to it by that name.
- **Planes by role:** `top plane`, `front plane`, `right plane`. Never a localized name (`Planta`) or a generated one (`Plane1`).
- **Faces and edges by feature + description:** `top face of Base`, `4 vertical edges of Base`. Never by index (`Face2`, `Edge14`), and never a face created by a fillet or chamfer.
- **Sketch axes:** coordinates inside a sketch are in that sketch plane's own (x, y). The first time a plane is used, state how its axes map to the model (`front plane: sketch x = model X, sketch y = up`). Don't mix sketch and model coordinates in one feature.
- **Relations next to numbers:** write computed positions out, with the relation beside them (`(±hx, ±hy) = (±42, ±22)`), so the builder doesn't have to compute and the intent survives.
- **Every value** has units or comes from PARAMETERS. Every parameter is used.
- **One way, one loop:** every extrude and cut goes one way from a named face or plane; no mid-plane or both directions (start from an offset plane). One closed profile per sketch: a ring is a revolve, several equal holes are one hole plus a pattern. Turned parts are one revolve sketched on the front plane about the part's vertical axis.
- **Helper planes** are numbered features (`Pin plane: reference plane · parallel to front plane · offset 25`); EXPECT counts features as the numbered lines.
- **Pattern copies** have no names: the pattern line states the order (`copy k at 72·(k−1)° counter-clockwise seen from the front; k = 1 is the seed`), and other lines refer to a copy as `<seed feature> #k`.
- **Order:** base body → main cuts and bosses → holes → patterns → fillets and chamfers.

## Delta spec

After a part is built, changes go out as a delta, not a new full spec:

```
DELTA: <name> v<n> → v<n+1>
CHANGED: <parameter> <old> → <new> · ...
AFFECTED: <n>. <Name> (<edit | rebuild | add | remove | none>: <what>) · ...
EXPECT: <updated checks>
```

- **edit**: same features, a value changes. The builder edits the dimension in place.
- **rebuild**: the topology changes (4 holes become 6, a pocket becomes a slot). The builder deletes and recreates that feature, and every feature after it that referenced it.
- **add** / **remove**: a feature that did not exist before, or no longer does.
- **none**: listed so the builder knows it was considered, e.g. a through-all cut that follows the new thickness on its own.

A delta always has EXPECT, with the new bbox, counts and volume. An assembly delta also lists the components and mates added or removed.

## Assembly spec

An assembly is not one big spec. Each custom part keeps its own part spec, and the parts are linked by shared parameters: the same name and value on both sides of an interface ([conventions](conventions.md#3-interfaces-between-parts)). The assembly spec only says how they go together, with exactly these lines:

```
ASSEMBLY: <name> v<n> · ground <instance> · units mm · file <project>-<name>-v<n>
COMPONENTS:
  <instance> = <part name> v<n>
  <instance> = <standard designation>, bought
MATES:
  <instance>.<named feature> <relation> <instance>.<named feature>
PLACED:
  <instance> · at (<x>, <y>, <z>) mm [· rotated (<rx>, <ry>, <rz>)°]
FREE: <what still moves, in words>
DRIVER: angle <instance>.<reference> to <instance>.<reference> · 0° = <pose> · positive = <rotation sense, seen from where>
EXPLODE: <only if using signed axes: +Y = up, +Z = front>
  <step>. <instance> · <direction> · <distance>
COLOURS:
  <part name> = #<rrggbb> [· transparent <0..1>]
RENDER: <file>.gif [· view <isometric | front | top | right | from (x, y, z)> [to (x, y, z)]] [· turn <degrees>°]
EXPECT: <n> components · <n> mates · no interference at DRIVER <angle>/<angle>/...° · <moving instance> origin at (<x>, <y>, <z>) / ...
```

| Line | Content |
|---|---|
| `ASSEMBLY` | name, version and the ground instance: the one that is fixed. Its origin is the assembly origin |
| `COMPONENTS` | one line per instance, with a short role name: a part spec by name and version, or a bought part by its standard designation (`608-2RS`, `ISO 4762 M5 × 16`) |
| `MATES` | one line per mate, between named features, axes or role planes (`pin.axis concentric block.Bore`). A reference is a feature name from that instance's own part spec, a role plane (front / top / right), or a feature name plus `axis` or a named face of it (`Pin body axis` only if the part spec has a feature `Pin body` that is a revolve, hole or cylinder), or a pattern copy (`Knuckle hole #3 axis`). Never face or edge indices. Identical instances each get their own lines. The relation is `concentric` (two axes), `coincident`, `distance <n>` or `parallel`. `· aligned` after a mate asks for normals that point the same way; any other note there is for the reader, the poses decide |
| `PLACED` | one line per instance except the ground part: its origin at a computed position in assembly mm, and optionally rotations about the assembly axes, X, then Y, then Z, in degrees; positions and rotations are written exactly, to 6 decimals. An instance with mates is a moving part, and its line is its pose at DRIVER 0°: every mate must already hold there within 0.01 mm. One without mates is fixed at its pose. Mates are only for what moves: the driven chain and its pins |
| `FREE` | what can still move once the mates are in, e.g. `pin turns about its axis`; `none` for a static assembly |
| `DRIVER` | the one angle mate that drives the motion, with its 0° pose and positive rotation sense (`positive = clockwise seen from the front`, or `counter-clockwise`); not repeated under MATES. `none` for a static assembly |
| `EXPLODE` | numbered steps, one instance and one direction per line; lines with the same step number move together, steps run in number order. Direction by role (up, down, front, back, left, right), signed model axes stated once, or `outward along <instance>.<axis reference>` (along that axis, away from the assembly origin) for parts on oblique axes; distance in mm. A rendered explode moves every instance except the ground part, in reverse assembly order: each leaves the way it would be taken out and ends in the open, not inside or behind another |
| `COLOURS` | only with RENDER; see § Render |
| `RENDER` | only when a GIF, animation or render was asked for; see § Render |
| `EXPECT` | component count, mate count (DRIVER included), no interference at DRIVER angles that cover the mechanism's real travel (a full turn: 0/90/180/270°; a hinge: its own range), and one motion check: a moving instance's origin at each of those angles, to 3 decimals (a named off-axis point if every moving origin stays put). A static assembly: no interference as placed |

No other lines: no parameters or notes.

### Render

When the user asks for a GIF, animation or render, these lines make the build end with it. Decide them from the design you just made:

```
COLOURS:
  housing = #a9adb2 · transparent 0.8
  latch-bolt = #6e2f2b
  spring = #c4c7ca
RENDER: door-latch-v1.gif · view from (0.4, 0.3, 1) to (1, 0.6, 0.8) · turn 60°
```

- **COLOURS:** one line per part in COMPONENTS, bought parts included, by its name without the version. The colours are those of the real materials (sRGB); a deep, unsaturated accent only where moving parts would otherwise blend together.
- **`transparent`** (0 opaque, 1 invisible) goes on parts that hide the motion, as much as it needs to be seen; it applies only during the motion.
- **`<file>.gif`** is `<project>-<name>-v<n>.gif`, written next to the assembly.
- **`view`** is where the camera looks from, in model axes (+X right, +Y up, +Z front): the direction from which this design's motion reads best, and a second one after `to` if the separated parts read better from elsewhere, with no line of them pointing at the camera. Default: isometric.
- **`turn`** is how far the DRIVER goes from 0° in its positive sense: 360° by default; less goes there and back.
- The renderer sets the rest: motion, explode in step order, hold, the same way back, loop; what the design does not have is left out.

Example: [pivot assembly](../../examples/pivot-v1.assembly.txt) with its parts [pivot-block](../../examples/pivot-block-v1.txt) and [pivot-pin](../../examples/pivot-pin-v1.txt). The lint script checks that `ASSEMBLY`, `COMPONENTS`, `MATES` and `EXPECT` are present, that every instance except the ground part is placed, the render lines, and that no reference is by index or localized name.

## For builder authors

What a builder (CAD agent or MCP server) should do with a spec. SolidWorks builders: also read [solidworks.md](solidworks.md). Before starting, check that the CAD program is running and the CAD tool answers. With several parts, build each in its own subagent, one at a time, given only the spec path: follow the feature order, check volume and bbox after each step, report every EXPECT item as pass/fail with the measured value, save to the spec's file name, and stop instead of improvising when the CAD tool lacks an operation ([subagent-pilot.md](subagent-pilot.md)). Never edit the spec: build the nearest equivalent and list each deviation. Stop and report instead of changing an interface dimension.

1. Map the roles to its own CAD program: top / front / right planes, "up" as the top-plane normal.
2. Create PARAMETERS as driving variables (SolidWorks global variables or equations, Onshape variables, Fusion user parameters) when it can; otherwise substitute the values.
3. Build the features in order, naming each one as the spec does.
4. Measure the result and compare it with EXPECT; report any difference instead of hiding it.
5. For a delta, apply only the listed edits and rebuilds, then check the new EXPECT.

Tested builders: `solidworks-hjbaard` ([test-run-3.md](test-run-3.md), [subagent-pilot.md](subagent-pilot.md)) and [sw_mcp](https://github.com/tylerstoltz/sw_mcp) for SolidWorks ([test-run-1.md](test-run-1.md)).
