# /// script
# dependencies = ["pywin32", "pillow"]
# ///
"""Render the GIF an assembly spec asks for: uv run make_gif.py <assembly spec> [--out <folder for the GIF>]

Reads COMPONENTS, DRIVER, EXPLODE, COLOURS and RENDER from the spec (build-spec.md § Render) and plays
a fixed sequence in SolidWorks' own scene: the DRIVER's motion, see-through parts fade to solid, the parts
separate step by step, hold, the same way back, loop. What the design does not have is left out.
<gif name>-stills.png next to it shows the start, a quarter of the motion and the fully exploded model.

The assembly <file>.SLDASM is looked for next to the spec and one folder up; the GIF is written
next to it. Components are matched to instances by file (<project>-<part>-v<n>); the k-th instance
of a part in COMPONENTS is the component with the k-th lowest instance number.

Needs a running SolidWorks (made on 2020, Spanish UI), pywin32 and Pillow. The assembly must not be
open already: it is opened here, restyled for the render and closed without saving.
"""
import math
import re
import sys
import tempfile
import time
from pathlib import Path

import pythoncom
import win32com.client
import win32com.client.dynamic
from PIL import Image, ImageChops, ImageDraw

import lint_spec

# Model axes as SolidWorks has them: up = top-plane normal = +Y, front = +Z, right = +X.
AXES = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}
ROLES = {"up": (0, 1, 0), "down": (0, -1, 0), "front": (0, 0, 1), "back": (0, 0, -1),
         "right": (1, 0, 0), "left": (-1, 0, 0)}
OUTWARD = re.compile(r"^outward along ([\w-]+)\.(.+) axis$")
MATE_ANGLE = 6  # swMateANGLE
TINY = 1e-6

SIDE, WINDOW = 600, 900  # px: the GIF, and the window it is captured in, larger so that scaling down smooths it
MOTION, FADE, EXPLODE = 36, 5, 48  # frames
FRAME_MS, HOLD_MS = 70, 1000
SAMPLE = 3  # every how many motion frames the parts are measured for the camera
FILL = 0.85  # of the picture, by the parts' boxes
DOT, DOT_SHIFT = 0.005, 0.05  # metres on screen (see Camera)
HIDE_ALL_TYPES = 198  # swViewDisplayHideAllTypes: planes, axes, origins, sketches
SHADED, SHADED_WITH_EDGES = 4, 5  # swViewDisplayMode_e


# --- Directions: no SolidWorks needed -------------------------------------------------------------

def unit(vector):
    length = math.hypot(*vector)
    if length < TINY:
        raise ValueError("zero-length direction")
    return tuple(v / length for v in vector)


def fixed_direction(text):
    """A role (up, front, ...) or signed model axis (+Y, -Z) as a unit vector."""
    if text in ROLES:
        return ROLES[text]
    sign = 1 if text[0] == "+" else -1
    return tuple(sign * v for v in AXES[text[1]])


def outward(axis, point):
    """The axis as a unit vector pointing away from the assembly origin, judged at a point of the part."""
    direction = unit(axis)
    along = sum(a * p for a, p in zip(direction, point))
    if abs(along) < TINY:
        raise ValueError(f"axis {axis} at {point} is square to the origin: outward is undefined")
    return direction if along > 0 else tuple(-v for v in direction)


def axis_steps(direction, mm):
    """A move of mm along direction as SolidWorks explode steps: [(axis index 0..2, signed mm)]."""
    return [(i, v * mm) for i, v in enumerate(direction) if abs(v * mm) > TINY]


def timeline(turn, see_through, explodes):
    """(frames, index of the frame to hold or None). A frame is (DRIVER angle, see-through 0..1, explode 0..1);
    equal frames are captured once. A turn under 360° goes there and back, so the loop closes."""
    if turn >= 360:
        angles = [i * 360 / MOTION for i in range(MOTION)]
    elif turn:
        angles = [round(turn * (1 - math.cos(math.tau * i / MOTION)) / 2, 3) for i in range(MOTION)]
    else:
        angles = [0.0]
    see = 1.0 if turn and see_through else 0.0
    motion = [(a, see, 0.0) for a in angles]
    fade = [(0.0, 1 - i / FADE, 0.0) for i in range(1, FADE + 1)] if see else []
    explode = [(0.0, 0.0, i / EXPLODE) for i in range(1, EXPLODE + 1)] if explodes else []
    back = explode[-3::-2] + fade[::-1] if explode else fade[-2::-1]
    out = motion + fade + explode
    return out + back, len(out) - 1 if fade or explode else None


def step_fractions(numbers, explode):
    """{step number: 0..1}: the steps share the explode evenly, one after another."""
    ordered = sorted(numbers)
    return {n: min(max(explode * len(ordered) - k, 0), 1) for k, n in enumerate(ordered)}


def smooth(u):
    return u * u * (3 - 2 * u)


def camera_axes(first, second, u):
    """The view's right, up and toward-the-camera axes, u of the way from one direction to the other.
    Moves by azimuth and elevation, so up stays up and no pair of directions passes through zero."""
    def angles(direction, other):
        x, y, z = direction if math.hypot(direction[0], direction[2]) > TINY else (other[0], direction[1], other[2])
        return math.atan2(x, z), math.atan2(direction[1], math.hypot(direction[0], direction[2]))
    (az, el), (az2, el2) = angles(first, second), angles(second, first)
    az += u * math.remainder(az2 - az, math.tau)
    el += u * (el2 - el)
    right = (math.cos(az), 0.0, -math.sin(az))
    toward = (math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az))
    up = (-math.sin(el) * math.sin(az), math.cos(el), -math.sin(el) * math.cos(az))
    return right, up, toward


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def extent(axes, boxes):
    """(centre along each axis, size of the square that holds the boxes) as seen by the camera."""
    spans = []
    for axis in axes:
        spans.append([end(sum(end(a * p, a * q) for a, p, q in zip(axis, box, box[3:])) for box in boxes)
                      for end in (min, max)])
    return tuple((a + b) / 2 for a, b in spans), max(b - a for a, b in spans[:2])


def framing(start, now, u):
    """The camera's (centre, size), u of the way from the motion's to this frame's own, never cutting this frame."""
    centre = tuple(a + u * (b - a) for a, b in zip(start[0], now[0]))
    off = max(abs(a - b) for a, b in zip(centre[:2], now[0]))
    return centre, max(start[1] + u * (now[1] - start[1]), now[1] + 2 * off)


# --- SolidWorks ---------------------------------------------------------------------------------------

def method(obj, *names):
    """Late binding reads zero-argument methods as properties unless flagged (needs a dynamic object)."""
    for name in names:
        obj._FlagAsMethod(name)
    return obj


def out_int():
    return win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)


def doubles(values):
    return win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(values))


def match_files(spec, stems):
    """{(part, version): [matching file stems]}: <project>-<part>-v<n>, or a bought part's designation."""
    found, taken = {}, set()
    for part, version in sorted(set(spec.components.values()), key=lambda p: -len(p[0])):  # connecting-rod before rod
        suffix = part.lower() if version is None else f"{part}-v{version}".lower()
        matches = [s for s in stems if (s == suffix or version is not None and s.endswith("-" + suffix)) and s not in taken]
        found[part, version] = matches
        taken.update(matches)
    return found


def instances(model, spec):
    """{instance: component}, matched by file name and instance number."""
    by_stem = {}
    for comp in method(model, "GetComponents").GetComponents(True):
        stem = Path(method(comp, "GetPathName").GetPathName()).stem.lower()
        by_stem.setdefault(stem, []).append(comp)
    result = {}
    for (part, version), stems in match_files(spec, by_stem).items():
        if version is None and not stems:
            print(f"skipping bought part {part}: no file to match")
            continue
        if len(stems) != 1:
            raise RuntimeError(f"{part} v{version}: {len(stems)} component files match, need 1")
        names = [i for i, p in spec.components.items() if p == (part, version)]
        comps = sorted(by_stem[stems[0]], key=lambda c: int(c.Name2.rsplit("-", 1)[1]))
        if len(comps) != len(names):
            raise RuntimeError(f"{part}: {len(names)} instances in the spec, {len(comps)} in the assembly")
        result.update(zip(names, comps))
    return result


def origins(comps):
    """Component origins in mm."""
    return {name: [v * 1000 for v in c.Transform2.ArrayData[9:12]] for name, c in comps.items()}


def driver_dimension(model, comps, driver):
    """The angle mate between the DRIVER's two instances, as its dimension parameter."""
    angles = []
    feature = method(model, "FirstFeature").FirstFeature()
    while feature:
        method(feature, "GetTypeName2", "GetFirstSubFeature", "GetNextFeature")
        if feature.GetTypeName2() == "MateGroup":
            sub = feature.GetFirstSubFeature()
            while sub:
                mate = method(sub, "GetSpecificFeature2", "GetNextSubFeature").GetSpecificFeature2()
                if getattr(mate, "Type", None) == MATE_ANGLE:
                    angles.append((sub.Name, {mate.MateEntity(i).ReferenceComponent.Name2 for i in range(2)}))
                sub = sub.GetNextSubFeature()
        feature = feature.GetNextFeature()
    wanted = {comps[i].Name2 for i in driver}
    names = [name for name, mated in angles if mated == wanted] if len(angles) > 1 else [n for n, _ in angles]
    if len(names) != 1:
        raise RuntimeError(f"{len(names)} angle mates between {driver}, need 1")
    dimension = model.Parameter(f"D1@{names[0]}")
    if dimension is None:
        raise RuntimeError(f"angle mate {names[0]} has no D1 dimension")
    return dimension


def axis_in_assembly(sw, comp, feature_name):
    """(axis, centre) of the first cylindrical face of a feature, in assembly mm."""
    part = method(comp, "GetModelDoc2").GetModelDoc2()
    feature = method(part, "FeatureByName").FeatureByName(feature_name) if part else None
    if feature is None:
        raise RuntimeError(f"{comp.Name2}: no feature {feature_name}")
    for face in method(feature, "GetFaces").GetFaces() or ():
        surface = method(face, "GetSurface").GetSurface()
        if method(surface, "IsCylinder").IsCylinder():
            box = method(face, "GetBox").GetBox()
            centre = [(box[i] + box[i + 3]) / 2 for i in range(3)]
            maths = method(method(sw, "GetMathUtility").GetMathUtility(), "CreateVector", "CreatePoint")
            axis = maths.CreateVector(doubles(surface.CylinderParams[3:6])).MultiplyTransform(comp.Transform2)
            point = maths.CreatePoint(doubles(centre)).MultiplyTransform(comp.Transform2)
            return axis.ArrayData, [v * 1000 for v in point.ArrayData]
    raise RuntimeError(f"{comp.Name2}: {feature_name} has no cylindrical face")


def moves(sw, spec, comps):
    """[(step number, instance, unit vector, mm)] in step order."""
    result, axes = [], {}  # axes: an outward axis is looked up once, not for every part that moves along it
    for step, name, direction, mm in sorted(spec.explode, key=lambda s: s[0]):
        match = OUTWARD.match(direction)
        if match:
            if match.groups() not in axes:
                axes[match.groups()] = axis_in_assembly(sw, comps[match.group(1)], match.group(2))
            vector = outward(*axes[match.groups()])
        else:
            vector = fixed_direction(direction)
        result.append((step, name, vector, mm))
    return result


def colour(comps, spec, see):
    """Override the components' appearance, see-through parts at see times their transparency."""
    for name, comp in comps.items():
        red, green, blue, transparency = spec.colours[spec.components[name][0]]
        # R, G, B, ambient, diffuse, specular, shininess, transparency, emission
        values = [red, green, blue, 1, 1, 0.5, 0.4, transparency * see, 0]
        comp.MaterialPropertyValues = doubles(values)
        if math.dist(values, comp.MaterialPropertyValues) > 0.01:  # stored as 8-bit
            raise RuntimeError(f"cannot colour {name}")


def select(model, group, assembly_name):
    method(model, "ClearSelection2").ClearSelection2(True)
    no_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    for i, comp in enumerate(group):
        # mark 1: AddExplodeStep2 ignores components selected any other way
        if not model.Extension.SelectByID2(f"{comp.Name2}@{assembly_name}", "COMPONENT", 0, 0, 0, i > 0, 1, no_callout, 0):
            raise RuntimeError(f"cannot select {comp.Name2}")


def add_explode_view(model, comps, plan, assembly_name):
    """The exploded view, and {step number: [(SolidWorks step, mm)]}: one SolidWorks step per axis and distance
    in a step number, moving every part that shares them (setting a step's distance costs ~0.65 s whatever it moves)."""
    method(model, "CreateExplodedView", "ShowExploded2")
    config = model.ConfigurationManager.ActiveConfiguration
    method(config, "GetNumberOfExplodeSteps", "GetExplodeStep", "DeleteExplodeStep")
    model.CreateExplodedView()
    view = method(model, "GetExplodedViewNames").GetExplodedViewNames()[0]
    while config.GetNumberOfExplodeSteps():  # the automatic chain step moves the ground part
        if not config.DeleteExplodeStep(config.GetExplodeStep(0).Name):
            raise RuntimeError("cannot delete the automatic explode step")
    steps = {}
    groups = {}
    for number, name, vector, mm in plan:
        for axis, signed in axis_steps(vector, mm):
            groups.setdefault((number, axis, round(signed, 6)), []).append(comps[name])
    for (number, axis, signed), group in groups.items():
        select(model, group, assembly_name)
        error = out_int()
        step = config.AddExplodeStep2(abs(signed) / 1000, axis, signed < 0, 0.0, -1, False, False, False, error)
        if step is None:
            raise RuntimeError(f"AddExplodeStep2 {group[0].Name2}: error {error.value}")
        steps.setdefault(number, []).append((step, abs(signed)))
    method(model, "ClearSelection2").ClearSelection2(True)
    model.ShowExploded2(False, view)  # making it shows it
    return view, steps


def show_exploded(model, view, steps, fractions, shown):
    """fractions: {step number: 0..1}. Setting a step's distance costs ~0.4 s a component, so only the steps
    that differ from shown (the state SolidWorks is in, updated here) are set."""
    for number, group in steps.items():
        want = fractions.get(number, 0)
        if shown.get(number) != want:
            for step, mm in group:
                step.ExplodeDistance = mm * want / 1000
            shown[number] = want
    model.ShowExploded2(False, view)
    if any(fractions.values()):
        model.ShowExploded2(True, view)


def shifts(plan, fractions):
    """{instance: how far the explode has moved it, mm}"""
    moved = {}
    for number, name, vector, mm in plan:
        moved[name] = [m + v * mm * fractions[number] for m, v in zip(moved.get(name, (0, 0, 0)), vector)]
    return moved


def check_explode(home, now, moved):
    for name, start in home.items():
        want = [a + b for a, b in zip(start, moved.get(name, (0, 0, 0)))]
        if math.dist(want, now[name]) > 0.01:
            raise RuntimeError(f"exploded {name} at {now[name]}, expected {want}")


def grab(model, folder):
    """The view as SolidWorks saves it."""
    method(model, "GraphicsRedraw2").GraphicsRedraw2()
    png = folder / "frame.png"
    png.unlink(missing_ok=True)
    error = model.SaveAs3(str(png), 0, 1)  # current version, silent
    if not png.exists():
        raise RuntimeError(f"SolidWorks saved no picture: error {error}")
    with Image.open(png) as image:
        return image.convert("RGB")


def square_window(model, folder):
    """Size the document window until its picture is square: WINDOW px, or what the screen allows."""
    view, side, border = model.ActiveView, WINDOW, (0, 0)
    view.FrameState = 0  # swWindowNormal
    for _ in range(3):
        view.FrameWidth, view.FrameHeight = side + border[0], side + border[1]
        width, height = grab(model, folder).size
        if width == height:
            return
        if any(border):  # the borders are known: the screen is too small for this side
            side = min(width, height)
        border = view.FrameWidth - width, view.FrameHeight - height
    raise RuntimeError(f"the window does not go square: {width} x {height}")


class Camera:
    """Points the view. SaveAs3 pictures more than the window shows, and off its centre, so a zoom to fit does not
    fit the picture: its scale and centre are measured once, on the model shrunk to a dot and moved."""

    def __init__(self, sw, model, axes, size, shoot):
        self.view = model.ActiveView
        self.maths = method(method(sw, "GetMathUtility").GetMathUtility(), "CreateVector", "CreateTransform")
        self.turn(axes)
        self.move(DOT / size, 1, 0)  # out of the picture
        empty = shoot()

        def dot_at(shift):
            self.move(DOT / size, shift, 0)
            box = ImageChops.difference(shoot(), empty).convert("L").point(lambda v: 255 * (v > 12)).getbbox()
            if box is None:
                raise RuntimeError("cannot measure the view: the model does not show")
            return (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        x, y = dot_at(0)
        pixels = (dot_at(DOT_SHIFT)[0] - x) / DOT_SHIFT  # per metre on screen
        self.fill = FILL * empty.width / pixels
        self.middle = (empty.width / 2 - x) / pixels, (y - empty.height / 2) / pixels

    def turn(self, axes):
        columns = [axis[row] for row in range(3) for axis in axes]
        self.view.Orientation3 = self.maths.CreateTransform(doubles(columns + [0, 0, 0, 1, 0, 0, 0]))

    def move(self, scale, x, y):
        self.view.Scale2 = scale
        self.view.Translation3 = self.maths.CreateVector(doubles([x, y, 0]))

    def point(self, axes, centre, size):
        self.turn(axes)
        scale = self.fill / size
        self.move(scale, *(m - scale * c for m, c in zip(self.middle, centre)))


def boxes_of(comps):
    """{instance: its box in the assembly, (x, y, z, x, y, z) in metres}"""
    return {name: method(c, "GetBox").GetBox(False, False) for name, c in comps.items()}


def render(sw, model, spec, assembly_name, frames, folder):
    """{frame: picture} of the distinct frames."""
    method(model, "EditRebuild3")  # solves the mates like ForceRebuild3, in a sixth of the time
    model.Extension.SetUserPreferenceToggle(HIDE_ALL_TYPES, 0, True)
    square_window(model, folder)
    comps = instances(model, spec)
    see_through = {name: c for name, c in comps.items() if spec.colours[spec.components[name][0]][3]}
    colour(comps, spec, frames[0][1])
    angles = list(dict.fromkeys(f[0] for f in frames))
    dimension = driver_dimension(model, comps, spec.driver) if len(angles) > 1 else None

    def drive(angle):
        if dimension:
            dimension.SystemValue = math.radians(angle)
            model.EditRebuild3()

    # The camera stands still during the motion, so it is fitted to all of it.
    reached = []
    for angle in angles[::SAMPLE]:
        drive(angle)
        reached += boxes_of(comps).values()
    drive(0)
    home, boxes = origins(comps), boxes_of(comps)
    first, second = spec.render.view, spec.render.view_to or spec.render.view
    axes = camera_axes(first, second, 0)
    start, size = extent(axes, reached)
    start = [sum(c * axis[i] for c, axis in zip(start, axes)) for i in range(3)]  # the point in the model
    camera = Camera(sw, model, axes, size, lambda: grab(model, folder))

    plan = moves(sw, spec, comps)
    exploded, steps = add_explode_view(model, comps, plan, assembly_name) if plan else (None, {})
    shown = {number: 1 for number in steps}  # as the steps were made; so the explode is captured from its end
    pictures, now = {}, (0.0, frames[0][1], 0.0)
    for frame in sorted(dict.fromkeys(frames), key=lambda f: (f[2] > 0, -f[2])):
        angle, see, explode = frame
        fractions = step_fractions(steps, explode)
        moved = shifts(plan, fractions)
        if angle != now[0]:
            drive(angle)
        if see != now[1]:
            colour(see_through, spec, see)
        if explode != now[2]:
            show_exploded(model, exploded, steps, fractions, shown)
            model.EditRebuild3()  # the floor shadow follows the parts only after a rebuild
            if explode in (1, 1 / EXPLODE):
                check_explode(home, origins(comps), moved)
        model.ActiveView.DisplayMode = SHADED if see else SHADED_WITH_EDGES  # edges of see-through parts hide the inside
        u = smooth(explode)
        axes = camera_axes(first, second, u)
        at = [[v + moved.get(name, (0, 0, 0))[i % 3] / 1000 for i, v in enumerate(box)] for name, box in boxes.items()]
        camera.point(axes, *framing(([dot(axis, start) for axis in axes[:2]], size), extent(axes[:2], at), u))
        pictures[frame] = grab(model, folder).resize((SIDE, SIDE), Image.LANCZOS)
        now = frame
        if len(pictures) % 20 == 0:
            print(f"  {len(pictures)} frames captured", flush=True)
    return pictures


# --- GIF ------------------------------------------------------------------------------------------------

def write_gif(path, pictures, hold):
    """A palette per frame: one for all would band the background's gradient."""
    durations = [HOLD_MS if i == hold else FRAME_MS for i in range(len(pictures))]
    first, *rest = [p.quantize(256) for p in pictures]
    first.save(path, save_all=True, append_images=rest, duration=durations, loop=0, optimize=False)


def write_stills(path, labelled):
    """[(label, picture)] side by side."""
    sheet = Image.new("RGB", (SIDE * len(labelled), SIDE))
    draw = ImageDraw.Draw(sheet)
    for i, (label, picture) in enumerate(labelled):
        sheet.paste(picture, (i * SIDE, 0))
        draw.text((i * SIDE + 10, 10), label, fill="black")
    sheet.save(path)


def read_spec(path):
    """(spec, assembly file)"""
    spec, errors = lint_spec.read_assembly(path.read_text(encoding="utf-8"))
    if spec.render is None and not errors:
        errors = ["no RENDER line"]
    if errors:
        raise SystemExit(f"{path}:\n  " + "\n  ".join(errors))
    for folder in (path.parent, path.parent.parent):
        assembly = folder / f"{spec.file}.SLDASM"
        if assembly.exists():
            return spec, assembly
    raise SystemExit(f"{spec.file}.SLDASM not found next to {path} or one folder up")


def solidworks():
    """SolidWorks by dynamic dispatch: a gen_py cache cannot change the object type under us."""
    running = pythoncom.GetActiveObject("SldWorks.Application").QueryInterface(pythoncom.IID_IDispatch)
    return win32com.client.dynamic.Dispatch(running)


def capture(sw, assembly, spec, frames):
    """Open the assembly, render the frames, close it without saving."""
    if method(sw, "GetOpenDocumentByName").GetOpenDocumentByName(str(assembly)) is not None:
        raise RuntimeError(f"close {assembly.name} first: this script discards its changes")
    errors, warnings = out_int(), out_int()
    model = sw.OpenDoc6(str(assembly), 2, 1, "", errors, warnings)  # assembly, silent
    if model is None:
        raise RuntimeError(f"OpenDoc6 failed: errors={errors.value}")
    title = method(model, "GetTitle").GetTitle()
    try:
        sw.ActivateDoc3(title, False, 0, out_int())
        window = model.ActiveView.FrameState
        with tempfile.TemporaryDirectory() as folder:
            pictures = render(sw, model, spec, assembly.stem, frames, Path(folder))
        model.ActiveView.FrameState = window  # the next document's window opens like this one
        return pictures
    finally:
        sw.CloseDoc(title)


def main(argv):
    started = time.time()
    out = Path(argv.pop(argv.index("--out") + 1)).resolve() if "--out" in argv else None
    argv = [a for a in argv if a != "--out"]
    if len(argv) != 1:
        raise SystemExit(__doc__)
    spec, assembly = read_spec(Path(argv[0]).resolve())
    gif = (out or assembly.parent) / spec.render.file
    gif.parent.mkdir(parents=True, exist_ok=True)
    turn = spec.render.turn if spec.driver else 0
    frames, hold = timeline(turn, any(c[3] for c in spec.colours.values()), bool(spec.explode))
    pictures = capture(solidworks(), assembly, spec, frames)
    write_gif(gif, [pictures[f] for f in frames], hold)
    stills = [("start", frames[0])] + [("a quarter of the motion", frames[MOTION // 4])] * bool(turn)
    stills += [("exploded", frames[hold])] * bool(spec.explode)
    sheet = gif.with_name(f"{gif.stem}-stills.png")
    write_stills(sheet, [(label, pictures[f]) for label, f in stills])
    print(f"{gif}: {len(frames)} frames, {gif.stat().st_size / 1e6:.1f} MB, {time.time() - started:.0f} s\n{sheet}")


if __name__ == "__main__":
    main(sys.argv[1:])
