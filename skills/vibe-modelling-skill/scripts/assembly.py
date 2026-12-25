"""Build and check the assembly of a spec that mates.py has read; build.py runs it.

The solidworks-mcp server checks and saves. Through COM: the insert (AddComponents3: 40 parts in one call, 1 s for
its 59), the DRIVER's angle (0.9 s for its 3.4) and the mates (AddMate5: the server mates faces only, not reference
planes, and refuses an angle of 0°).
"""
import contextlib
import math
import os
from dataclasses import replace

import pythoncom
import win32com.client

import mates as m
from make_gif import doubles, driver_dimension, match_files, method, out_int, set_angle

MATE_TYPES = {"coincident": 0, "concentric": 1, "parallel": 3, "distance": 5, "angle": 6}  # swMateType_e
CLOSEST = 2  # swMateAlignCLOSEST: the parts already stand at their poses
MATE_OK = 1  # swAddMateError_NoError
TILT = 1e-5  # sin of the angle a driver plane may be off
PART_REACH = 100.0  # mm: what a turn off the pose counts for, for a part whose faces are not read yet


class Stop(Exception):
    """The build cannot go on; the message says why."""


@contextlib.contextmanager
def held(sw):
    """CommandInProgress for a whole build: SolidWorks does not redraw between calls. Five parts took 56 s, not
    158, with the same volumes. It counts, so it is released until SolidWorks reports it off: also what a killed run left."""
    release(sw)
    sw.CommandInProgress = True
    try:
        yield
    finally:
        release(sw)


def release(sw):
    for _ in range(100):
        if not sw.CommandInProgress:
            return
        sw.CommandInProgress = False


def texts(values):
    return win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, list(values))


def part_files(assembly, folder):
    """({instance: SLDPRT}, errors), from the files next to the spec."""
    stems = {p.stem.lower(): p for p in folder.glob("*.SLDPRT") if not p.name.startswith("~$")}
    files, errors = {}, []
    for (part, version), found in match_files(assembly, stems).items():
        if version is not None:  # what stands before the part must be the assembly's <project>-: rod is not connecting-rod
            found = [s for s in found if assembly.file.lower().startswith(s[:-len(f"{part}-v{version}")])]
        what = f"{part} v{version}" if version else f"bought part {part}"
        if len(found) == 1:
            files.update({i: stems[found[0]] for i, p in assembly.components.items() if p == (part, version)})
        else:
            want = f"<project>-{part}-v{version}.SLDPRT" if version else f"{part}.SLDPRT"
            errors.append(f"{what}: {'several files match' if found else 'no file'}, need {want} in {folder}")
    ground = [i for i, p in assembly.components.items() if p == assembly.components.get(assembly.ground)]
    if ground and ground[0] != assembly.ground:  # inserted first, and make_gif.py counts instances in spec order
        errors.append(f"list {assembly.ground} before {ground[0]} in COMPONENTS: the ground part is inserted first")
    return files, errors


# --- Reading and mating through COM ---------------------------------------------------------------------

def face_surface(face):
    """The cylinder or flat face as a Surface in its part's coordinates, or None."""
    method(face, "GetSurface", "GetBox")
    box = [v * 1000 for v in face.GetBox()]
    centre = tuple((box[i] + box[i + 3]) / 2 for i in range(3))
    size = [abs(box[i + 3] - box[i]) for i in range(3)]
    shape = method(face.GetSurface(), "IsCylinder", "IsPlane")
    if shape.IsCylinder():
        *point, ax, ay, az, radius = shape.CylinderParams
        axis = m.along((0, 0, 0), (ax, ay, az), 1)
        point = [v * 1000 for v in point]
        middle = m.along(point, axis, m.dot([c - p for c, p in zip(centre, point)], axis))
        half = sum(abs(a) * s for a, s in zip(axis, size)) / 2
        return m.Surface("axis", middle, axis, half, (), radius * 1000, tuple(box))
    if shape.IsPlane():
        root = tuple(v * 1000 for v in shape.PlaneParams[3:6])
        normal = tuple(face.Normal)
        # the box centre of a slanted face can lie off its plane
        middle = m.along(centre, normal, m.dot([r - c for r, c in zip(root, centre)], normal))
        return m.Surface("plane", middle, normal, math.hypot(*size) / 2, (), 0.0, tuple(box))
    return None


def surfaces_of(comp):
    """(surfaces with their feature names, reach) of a component's part. A face merged from several
    features belongs to each of them."""
    found, names = {}, {}
    feature = method(comp, "FirstFeature").FirstFeature()
    while feature:
        method(feature, "GetNextFeature", "GetFaces")
        for face in feature.GetFaces() or ():
            surface = face_surface(face)
            if surface:
                key = (surface.kind, *(round(v, 4) for v in (*surface.key, surface.radius)))
                found[key] = surface
                names.setdefault(key, []).append(feature.Name)
        feature = feature.GetNextFeature()
    surfaces = [replace(s, features=tuple(dict.fromkeys(names[k]))) for k, s in found.items()]
    reach = max((math.hypot(*(max(abs(s.key[i]), abs(s.key[i + 3])) for i in range(3))) for s in surfaces), default=1.0)
    return surfaces, reach


def role_plane(comp, role):
    """The first, second or third reference plane of the component: its name depends on the language."""
    left = ("front", "top", "right").index(role)
    feature = method(comp, "FirstFeature").FirstFeature()
    while feature:
        method(feature, "GetTypeName2", "GetNextFeature")
        if feature.GetTypeName2() == "RefPlane":
            if not left:
                return feature
            left -= 1
        feature = feature.GetNextFeature()
    raise Stop(f"{comp.Name2} has no {role} plane")


def select(model, comp, ref, surface, pose, append):
    """Select what a mate means; surface is in assembly coordinates at the pose. Faces are fetched anew each time: a rebuild disconnects them. The same axis or
    plane and radius make it the same face; its box is approximate (off by 1 mm after a rebuild, measured) and
    only picks between two faces that mate alike."""
    if ref.kind == "plane":
        done = method(role_plane(comp, ref.name), "Select2").Select2(append, 1)
    else:
        feature = method(comp, "FeatureByName").FeatureByName(surface.features[0])
        faces = [(math.dist(s.key, surface.key), n, f) for n, f in enumerate(method(feature, "GetFaces").GetFaces() or ())
                 if (s := face_surface(f)) and s.kind == surface.kind and abs(s.radius - surface.radius) < 1e-4
                 and m.same("coincident", m.placed(s, pose), surface)]
        data = method(model.SelectionManager, "CreateSelectData").CreateSelectData()
        data.Mark = 1
        done = bool(faces) and method(min(faces)[2], "Select4").Select4(append, data)
    if not done:
        raise Stop(f"cannot select {ref.instance}.{ref.text}")


def matrix(pose):
    """A pose as MathTransform data: rotation column-major, then the shift in m."""
    rotation, shift = pose
    return [rotation[r][c] for c in range(3) for r in range(3)] + [v / 1000 for v in shift] + [1, 0, 0, 0]


def listing(moved):
    return ", ".join(f"{i} by {d:.3f} mm" for i, d in moved.items())


def now(comp):
    data = comp.Transform2.ArrayData  # as matrix() writes it
    return tuple(tuple(data[3 * c + r] for c in range(3)) for r in range(3)), tuple(v * 1000 for v in data[9:12])


class Builder:
    def __init__(self, call, sw, plan):
        self.call, self.sw, self.plan = call, sw, plan
        self.poses = {i: m.pose(*p) for i, p in plan.assembly.placed.items()}
        self.poses[plan.assembly.ground] = m.pose(0, 0, 0, 0, 0, 0)
        self.moving = plan.moves
        self.angle = None  # the DRIVER's dimension
        self.model, self.comps, self.surfaces, self.reach = None, {}, {}, {}

    async def server(self, name, /, **args):
        result = await self.call(name, args)
        if not result.get("ok"):
            raise Stop(f"{name}({', '.join(map(str, args.values()))}): {result.get('error')}")
        return result

    async def insert(self, files):
        """Every part at its pose, the ground part first; those not in MOVES are fixed there."""
        ground = self.plan.assembly.ground
        title = (await self.server("new_assembly"))["title"]
        self.model = method(self.sw, "GetOpenDocumentByName").GetOpenDocumentByName(title) or self.sw.ActiveDoc
        order = [ground] + [i for i in self.plan.assembly.components if i != ground]
        made = method(self.model, "AddComponents3").AddComponents3(
            texts(str(files[i]) for i in order), doubles(v for i in order for v in matrix(self.poses[i])), texts("" for _ in order)) or ()
        if len(made) != len(order) or None in made:
            raise Stop(f"SolidWorks inserted {sum(c is not None for c in made)} of {len(order)} components")
        self.comps = dict(zip(order, made))
        away = {i: d for i, c in self.comps.items() if (d := m.drift(self.poses[i], now(c), PART_REACH)) > m.TOL}
        if away:
            raise Stop(f"inserted off their poses: {listing(away)}")
        self.fix([i for i in order if i not in self.moving])
        by_file = {}
        for i in dict.fromkeys(r.instance for mate in (*self.plan.mates, *([self.plan.driver] if self.plan.driver else []))
                               for r in (mate.a, mate.b)):
            if files[i] not in by_file:
                by_file[files[i]] = surfaces_of(self.comps[i])
            self.surfaces[i], self.reach[i] = by_file[files[i]]

    def fix(self, fixed):
        """Fix these components, and check that they and no others are."""
        method(self.model, "ClearSelection2", "FixComponent").ClearSelection2(True)
        data = method(self.model.SelectionManager, "CreateSelectData").CreateSelectData()
        for i in fixed:
            method(self.comps[i], "Select4").Select4(True, data, False)
        self.model.FixComponent()
        self.model.ClearSelection2(True)
        wrong = [i for i, c in self.comps.items() if bool(method(c, "IsFixed").IsFixed()) != (i in fixed)]
        if wrong:
            raise Stop(f"fixed though in MOVES, or free though not: {', '.join(wrong)}")

    def match(self, mate):
        """The pair of surfaces a mate means, at the poses, and a note."""
        sides = [[m.placed(s, self.poses[r.instance]) for s in m.candidates(r, self.surfaces.get(r.instance, []), self.reach.get(r.instance, 1.0))]
                 for r in (mate.a, mate.b)]
        return m.pick(mate, *sides)

    def left_pose(self):
        """Parts that are not at their DRIVER 0° pose, with the distance."""
        away = {i: m.drift(self.poses[i], now(self.comps[i]), self.reach[i]) for i in self.moving}
        return {i: d for i, d in away.items() if d > m.TOL}

    def add(self, mate, pair, flip=False):
        """Make a mate and return the parts it moved off their poses."""
        method(self.model, "ClearSelection2").ClearSelection2(True)
        for ref, surface, append in ((mate.a, pair[0], False), (mate.b, pair[1], True)):
            select(self.model, self.comps[ref.instance], ref, surface, self.poses[ref.instance], append)
        kind = mate.relation
        if kind == "coincident" and "axis" in (pair[0].kind, pair[1].kind):  # what is selected is the cylinder, not its axis
            kind = "concentric" if pair[0].kind == pair[1].kind else "distance"
        mm, error = mate.distance / 1000, out_int()
        made = self.model.AddMate5(MATE_TYPES[kind], CLOSEST, flip, mm, mm, mm, 1.0, 1.0, 0.0, 0.0, 0.0, False, False, 0, error)
        method(self.model, "ClearSelection2").ClearSelection2(True)
        if made is None or error.value != MATE_OK:
            raise Stop(f"{mate.label}: SolidWorks refuses the mate (AddMate5 error {error.value}"
                       f"{', over-defined' if error.value == 5 else ''})")
        method(self.model, "ForceRebuild3").ForceRebuild3(False)
        return self.left_pose()

    async def undo_last(self):
        """Delete the last mate and put the moving parts back at their poses."""
        await self.server("delete_mate", name=(await self.server("list_components"))["mates"][-1]["name"])
        maths = method(method(self.sw, "GetMathUtility").GetMathUtility(), "CreateTransform")
        for i in self.moving:
            self.comps[i].Transform2 = maths.CreateTransform(doubles(matrix(self.poses[i])))
        method(self.model, "ForceRebuild3").ForceRebuild3(False)

    async def mate(self, mate, pair):
        moved = self.add(mate, pair)
        if moved and mate.relation == "distance":  # it solved to the mirrored side
            await self.undo_last()
            moved = self.add(mate, pair, flip=True)
        if moved:
            raise Stop(f"{mate.label}: makes parts leave their poses: {listing(moved)}")

    # --- Motion ---

    def add_driver(self, pair, flip=False):
        moved = self.add(self.plan.driver, pair, flip)
        if moved:
            raise Stop(f"{self.plan.driver.label}: makes parts leave their poses: {listing(moved)}")
        self.angle = driver_dimension(self.model, self.comps, self.plan.assembly.driver)

    async def turn(self, angle):
        set_angle(self.model, self.angle, angle)
        if method(self.model.Extension, "GetWhatsWrongCount").GetWhatsWrongCount():
            broken = [f"{x['name']}: {x['error']['cause']}" for x in (await self.server("list_components"))["mates"]
                      if "error" in x and not x["error"]["warning"]]
            if broken:
                raise Stop(f"DRIVER at {angle:g}°: the mates do not solve: {'; '.join(broken)}")

    async def turns_positive(self, angle):
        """Whether the DRIVER turns the way its 'positive =' says, seen at an angle off 0 and 180°."""
        moved = next(r.instance for r in (self.plan.driver.a, self.plan.driver.b) if r.instance in self.moving)
        await self.turn(angle)
        axis = m.turn_axis(self.poses[moved][0], now(self.comps[moved])[0])
        await self.turn(0)
        return m.dot(axis, self.plan.sense) * math.sin(math.radians(angle)) > 0

    def origins_off(self, k):
        """Failing origins at the k-th angle."""
        out = []
        for i, (points, tolerance) in self.plan.origins.items():
            at = now(self.comps[i])[1]
            if any(abs(a - b) > tolerance for a, b in zip(at, points[k])):
                where = f"DRIVER {self.plan.angles[k]:g}°" if self.plan.driver else "as placed"
                out.append(f"{where}: {i} origin at ({', '.join(f'{v:.3f}' for v in at)}), "
                           f"expected ({', '.join(f'{v:g}' for v in points[k])})")
        return out

    async def flip_driver(self, pair, flip):
        await self.undo_last()
        self.add_driver(pair, flip)

    async def walk(self, clashes=True):
        """(failing origins, overlaps) at every angle EXPECT lists."""
        off, overlaps = [], []
        for k, angle in enumerate(self.plan.angles):
            if self.plan.driver:
                await self.turn(angle)
            off += self.origins_off(k)
            if clashes:
                names = {c.Name2: i for i, c in self.comps.items()}
                where = f"DRIVER {angle:g}°" if self.plan.driver else "as placed"
                for pair in (await self.server("check_interference"))["interferences"]:
                    overlaps.append(f"{where}: {' and '.join(names.get(n, n) for n in pair['components'])} overlap by {pair['volume_mm3']:.3f} mm³")
        if self.plan.driver:
            await self.turn(0)
            moved = self.left_pose()
            if moved:  # a linkage that snapped to its other solution on the way
                off.append(f"back at DRIVER 0°, parts are off their poses: {listing(moved)}")
        return off, overlaps

    async def drive(self, pair):
        """Make the DRIVER, turn it the right way and return (what fails at the angles, notes)."""
        sense = self.plan.sense
        self.add_driver(pair)
        probe = next((a for a in self.plan.angles if abs(math.sin(math.radians(a))) > TILT), None)
        flip = bool(sense) and probe is not None and not await self.turns_positive(probe)
        if flip:
            await self.flip_driver(pair, flip)
        off, overlaps = await self.walk()
        unknown = "turning sense not checked: neither EXPECT nor DRIVER's 'positive = ...' tells it"
        if probe is None:
            return off + overlaps, [unknown]
        if sense and not off:
            return overlaps, []
        await self.flip_driver(pair, not flip)
        fits = not (await self.walk(clashes=False))[0]
        if off and fits and not sense:
            return (await self.walk())[1], []
        if off:
            hint = ["EXPECT's origins fit the opposite of DRIVER's 'positive = ...': one of the two is wrong"] if fits else []
            return off + hint + overlaps, []
        await self.flip_driver(pair, flip)
        return overlaps, [unknown] if fits else []


async def build(call, sw, plan, files, target, equations=None):
    """(failures, notes) of the assembly; saved to target only without failures.
    equations(components) gives the assembly equations (interface sizes), set before the save."""
    builder, notes = Builder(call, sw, plan), [f"not checked: {item}" for item in plan.unchecked]
    ours = {os.path.normcase(f) for f in files.values()}
    before = {d["title"] for d in (await call("list_documents", {}))["documents"]}
    fails = []
    try:
        await builder.insert(files)
        pairs = []
        for mate in (*plan.mates, *([plan.driver] if plan.driver else [])):
            try:
                *pair, note = builder.match(mate)
                pairs.append(pair)
                if note:
                    notes.append(f"{mate.label}: {note}")
            except LookupError as error:
                fails.append(f"{mate.label}: {error.args[0]}")
        if fails:
            return [f"{len(fails)} mates do not hold at the PLACED poses; nothing mated or saved"] + fails, notes
        for k in m.mate_order(plan.mates):
            await builder.mate(plan.mates[k], pairs[k])
        if plan.driver:
            fails, more = await builder.drive(pairs[-1])
            notes += more
        else:
            fails = sum(await builder.walk(), [])
        components = await builder.server("list_components")
        listed = components["mates"]
        fails += [f"mate {x['name']}: {x['error']}" for x in listed if "error" in x]
        if len(listed) != len(pairs):
            fails.append(f"{len(listed)} mates in the assembly, the spec has {len(pairs)}")
        if not fails and equations:
            solved = await builder.server("set_equations", equations=equations(components["components"]))
            fails += [f"fails to rebuild after the interface equations: {f}" for f in solved["failing_features"]]
        if not fails:
            await builder.server("save_assembly", path=str(target))
    except (Stop, pythoncom.com_error) as error:
        fails.append(str(error))
    finally:
        await call("close_part", {"save": False})
        for d in (await call("list_documents", {}))["documents"]:  # inserting opened the parts
            if d["title"] not in before and os.path.normcase(d["path"]) in ours:
                sw.CloseDoc(d["title"])
    return fails, notes
