# /// script
# dependencies = ["pywin32", "pillow"]
# ///
"""Render the GIF an assembly spec asks for: uv run make_gif.py <assembly spec>

Reads COMPONENTS, DRIVER, EXPLODE, COLOURS and RENDER from the spec (build-spec.md § Render)
and plays a fixed sequence: turn the DRIVER, explode
step by step, hold, collapse in reverse, loop.

Every distinct pose is captured once and saved as it is made, in <gif name>.frames/<spec key>/: a render
that dies is resumed by running the same command again.
The assembly <file>.SLDASM is looked for next to the spec and one folder up; the GIF is written
next to it. Components are matched to instances by file (<project>-<part>-v<n>); the k-th instance
of a part in COMPONENTS is the component with the k-th lowest instance number.

Usage: make_gif.py <assembly spec> [--out <folder for the GIF and frames>] [--stills]

--stills renders no GIF: one PNG, <gif name>-stills.png, with the start pose, a quarter turn of the
DRIVER and the fully exploded model side by side (the same frames, so the GIF reuses them).

Needs a running SolidWorks (made on 2020, Spanish UI), pywin32 and Pillow. Frames are TIFF print
captures at 200 dpi (see grab). The assembly must not be open already: it is opened here, restyled
for the render and closed without saving.
"""
import math
import hashlib
import re
import struct
import sys
import tempfile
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
VIEWS = {"front": 1, "right": 4, "top": 5, "isometric": 7}  # swStandardViews_e
SECTION_PLANES = {"front": 0, "top": 1, "right": 2}  # the view's own reference plane, in feature order
OUTWARD = re.compile(r"^outward along ([\w-]+)\.(.+) axis$")
MATE_ANGLE = 6  # swMateANGLE
MARGIN = 1.08  # canvas around the largest extent of the model
TINY = 1e-6
FRAME_FILE = "{key}@{box}.png"  # the trimmed frame, with its place in the capture in the name

# Look. The default document scene draws an image backdrop with a horizon and floor,
# "shadows in shaded mode" streaks the floor, edges outline every fin through a
# transparent body, and the default lights all sit beside or behind the view, so faces
# turned to the camera get only the 0.3 ambient and render near-black.
SHADOWS_TOGGLE = 131  # swDisplayShadowsInShadedMode: user preferences, restored after
# Frames are TIFF print captures: the view is re-rendered at the print DPI and smooth, unlike SaveBMP,
# which is the screen buffer (no anti-aliasing, whatever the display option says). On a 1920 x 869
# graphics area, 200 dpi on a 17 x 11 in page gives about 2.1x the screen pixels, 3400 x 2200.
TIFF_PREFS = (6, 9, 10, 11)  # swTiffScreenOrPrintCapture, PrintDPI, PrintPaperSize, PrintScaleFactor
PRINT_CAPTURE, CAPTURE_DPI, PAPER_TABLOID_LANDSCAPE, SCALE_PERCENT = 1, 200, 2, 100
SHADED = 4  # swViewDisplayMode_Shaded, without edges
WHITE = 0xFFFFFF
AMBIENT, KEY, FILL = 0.3, 0.7, 0.25  # light intensities
KEY_DIRECTION = (4, 6, 5)  # view coordinates: from the upper right, in front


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


def turn_angles(render):
    """The DRIVER angle of each turn frame. An angle mate stops at 360°: further turns repeat the same poses."""
    return [i * render.turn / render.turn_frames % 360 for i in range(render.turn_frames)]


def frame_plan(render, step_numbers):
    """(turn, collapsed, explode): the frames of the GIF, in order, as hashable poses.
    Poses are ("turn", angle) and ("explode", step, i); equal poses are one frame."""
    turn = [("turn", round(a, 3)) for a in turn_angles(render)]
    explode = [("explode", n, i) for n in sorted(step_numbers) for i in range(1, render.explode_frames + 1)]
    return turn, ("turn", 0.0), explode


def frame_key(pose):
    return "-".join(f"{v:g}" if isinstance(v, float) else str(v) for v in pose)


def spec_key(text, assembly):
    """Frames are reusable while the spec and the assembly file are the same."""
    return hashlib.sha1(text.encode() + str(assembly.stat().st_mtime_ns).encode()).hexdigest()[:10]


def load_frame(folder, key):
    """(box, image) saved earlier, or None."""
    for path in folder.glob(f"{key}@*.png"):
        with Image.open(path) as image:
            return tuple(int(v) for v in path.stem.split("@")[1].split(",")), image.convert("RGB")


def save_frame(folder, key, frame):
    folder.mkdir(parents=True, exist_ok=True)
    box = ",".join(str(v) for v in frame[0])
    frame[1].save(folder / FRAME_FILE.format(key=key, box=box), compress_level=1)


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


def colour(comps, spec):
    """Override each component's appearance, so nothing depends on the saved files."""
    for name, comp in comps.items():
        red, green, blue, transparency = spec.colours[spec.components[name][0]]
        # R, G, B, ambient, diffuse, specular, shininess, transparency, emission
        values = [red, green, blue, 1, 1, 0.4, 0.35, transparency, 0]
        comp.MaterialPropertyValues = doubles(values)
        if math.dist(values, comp.MaterialPropertyValues) > 0.01:  # stored as 8-bit
            raise RuntimeError(f"cannot colour {name}")


def light(model):
    """Ambient 0.3, the first directional light as a key from the camera side, the rest as fill."""
    put = model._oleobj_.GetIDsOfNames("LightSourcePropertyValues")
    keyed = False
    for i in range(method(model, "GetLightSourceCount").GetLightSourceCount()):
        # [type (a long stored in the double's bits), diffuse, r, g, b, x, y, z, ..., [15] ambient]
        values = list(model.LightSourcePropertyValues(i))
        kind = struct.unpack("<q", struct.pack("<d", values[0]))[0]
        if kind == 1:  # ambient
            values[15] = AMBIENT
        elif kind == 4 and not keyed:  # directional
            values[1], values[5:8], keyed = KEY, KEY_DIRECTION, True
        elif kind == 4:
            values[1] = FILL
        model._oleobj_.Invoke(put, 0, pythoncom.DISPATCH_PROPERTYPUT, 0, i, doubles(values))
    if not keyed:
        raise RuntimeError("no directional light to use as key")


def stage(model):
    """Plain white background, no edges, new lights: all in the document, discarded on close."""
    scene = method(model.ConfigurationManager.ActiveConfiguration, "GetScene").GetScene()
    scene.BackgroundType = 1  # swBackgroundType_Plain
    scene.BackgroundTopGradientColor = WHITE  # the plain colour
    model.ActiveView.DisplayMode = SHADED
    light(model)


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


def check_explode(home, now, plan, fractions):
    for name, start in home.items():
        want = list(start)
        for number, part, vector, mm in plan:
            if part == name:
                want = [w + v * mm * fractions.get(number, 0) for w, v in zip(want, vector)]
        if math.dist(want, now[name]) > 0.01:
            raise RuntimeError(f"exploded {name} at {now[name]}, expected {want}")


def grab(model, folder):
    """(box, image) of the view as a TIFF print capture, about 2x the screen pixels. SaveBMP is no
    option: it copies the screen buffer, unsmoothed, and a larger size only enlarges its pixels."""
    method(model, "GraphicsRedraw2").GraphicsRedraw2()
    tiff = folder / "frame.tif"
    errors, warnings = out_int(), out_int()
    no_options = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    if not model.Extension.SaveAs(str(tiff), 0, 1, no_options, errors, warnings):  # current version, silent
        raise RuntimeError(f"TIFF export failed: error {errors.value}")
    with Image.open(tiff) as image:
        box, frame = trim(image.convert("RGB"))
    if box[0] == 0 or box[1] == 0 or box[2] == image.width or box[3] == image.height:
        raise RuntimeError(f"the model reaches the edge of the {image.size} capture")
    return box, frame


def trim(frame):
    """(box, image) of what differs from the white background."""
    empty = Image.new("RGB", frame.size, "white")
    box = ImageChops.difference(frame, empty).convert("L").point(lambda v: 255 * (v > 12)).getbbox()
    return box, frame.crop(box)


def show_section(model, view, mm):
    """A display-only cut at mm from the origin toward the camera, the camera side away; return the
    view manager, whose RemoveSectionView ends it. The plane is the view's own (front, top or right),
    whose normal points at the camera."""
    planes, feature = [], method(model, "FirstFeature").FirstFeature()
    while feature is not None and len(planes) < 3:
        method(feature, "GetTypeName2", "GetNextFeature")
        if feature.GetTypeName2() == "RefPlane":
            planes.append(feature)
        feature = feature.GetNextFeature()
    manager = method(model.ModelViewManager, "CreateSectionViewData", "RemoveSectionView")
    data = manager.CreateSectionViewData()
    data.FirstPlane = planes[SECTION_PLANES[view]]
    data.FirstOffset = mm / 1000
    data.GraphicsOnlySection = True
    if not manager.CreateSectionView(data):
        raise RuntimeError("SolidWorks made no section view")
    return manager


def render(sw, model, spec, assembly_name, poses, save):
    """Capture each pose in poses (turns first, then explode frames in order) and save(pose, frame) it."""
    comps = instances(model, spec)
    method(model, "ShowNamedView2").ShowNamedView2("", VIEWS[spec.render.view])
    stage(model)
    colour(comps, spec)
    dimension = driver_dimension(model, comps, spec.driver) if spec.render.turn_frames else None
    angle = 0.0
    if dimension:
        dimension.SystemValue = 0
        method(model, "EditRebuild3").EditRebuild3()  # solves the mates like ForceRebuild3, in a sixth of the time
    home = origins(comps)
    plan = moves(sw, spec, comps)
    view, steps = add_explode_view(model, comps, plan, assembly_name)
    folder = Path(tempfile.mkdtemp())

    # The camera is fitted once, on the fully exploded state.
    shown, everything = {}, {number: 1 for number in steps}
    show_exploded(model, view, steps, everything, shown)
    check_explode(home, origins(comps), plan, everything)
    method(model, "ViewZoomtofit2").ViewZoomtofit2()
    show_exploded(model, view, steps, {}, shown)
    # The turn frames come first: cut them, then show whole parts for the explode.
    section = None if spec.render.section is None else show_section(model, spec.render.view, spec.render.section)

    for pose in poses:
        if pose[0] != "turn" and section:
            section.RemoveSectionView()
            section = None
        if pose[0] == "turn":
            if dimension and pose[1] != angle:
                angle = pose[1]
                dimension.SystemValue = math.radians(angle)
                method(model, "EditRebuild3").EditRebuild3()
        else:
            _, number, i = pose
            if dimension and angle:
                angle = 0.0
                dimension.SystemValue = 0
                method(model, "EditRebuild3").EditRebuild3()
            done = {n: 1 for n in steps if n < number}
            show_exploded(model, view, steps, {**done, number: i / spec.render.explode_frames}, shown)
        save(pose, grab(model, folder))
        print(f"  captured {frame_key(pose)}", flush=True)
    if any(p[0] == "explode" for p in poses):
        check_explode(home, origins(comps), plan, shown)  # the last explode frame left every step as asked


# --- GIF ------------------------------------------------------------------------------------------------

def crop_box(frames, width, height):
    """One box around all trimmed frames, at width:height."""
    boxes = [box for box, _ in frames]
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
    tall = max(bottom - top, (right - left) * height / width) * MARGIN
    wide = tall * width / height
    cx, cy = (left + right) / 2, (top + bottom) / 2
    return cx - wide / 2, cy - tall / 2, cx + wide / 2, cy + tall / 2


def place(frame, box, size):
    """The trimmed frame on white, cropped to box and scaled to size."""
    (left, top, right, bottom), (x, y) = (round(v) for v in box), frame[0][:2]
    canvas = Image.new("RGB", (right - left, bottom - top), "white")
    canvas.paste(frame[1], (x - left, y - top))
    return canvas.resize(size, Image.LANCZOS)


def write_gif(path, settings, turn, collapsed, explode):
    """Turn, explode, hold, collapse, loop. The crop fits the collapsed model, then widens with the explode."""
    size = (settings.width, settings.height)
    still = turn + [collapsed]
    near = crop_box(still, *size)
    turn, collapsed = [place(f, near, size) for f in turn], place(collapsed, near, size)
    explode = [place(f, crop_box(still + explode[:i + 1], *size), size) for i, f in enumerate(explode)]
    # One palette for every frame, so colours do not flicker.
    sample = [collapsed] + turn[len(turn) // 4:len(turn) // 4 + 1] + explode[-1:]
    mosaic = Image.new("RGB", (size[0] * len(sample), size[1]))
    for i, frame in enumerate(sample):
        mosaic.paste(frame, (i * size[0], 0))
    palette = mosaic.quantize(256)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE)
              for f in turn + [collapsed] + explode + explode[-2::-1]]
    durations = [settings.frame_ms] * len(frames)
    if explode:
        durations[len(turn) + len(explode)] = round(settings.hold * 1000)  # the fully exploded frame
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
    return len(frames)


def stills(path, settings, frames):
    """Side by side on one canvas: [(label, frame)], one crop around all of them."""
    size = (settings.width, settings.height)
    box = crop_box([f for _, f in frames], *size)
    sheet = Image.new("RGB", (size[0] * len(frames), size[1]), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (label, frame) in enumerate(frames):
        sheet.paste(place(frame, box, size), (i * size[0], 0))
        draw.text((i * size[0] + 10, 10), label, fill="black")
    sheet.save(path)


def read_spec(path):
    """(spec, assembly file, the whole spec text: the frames depend on all of it)."""
    text = path.read_text(encoding="utf-8")
    spec, errors = lint_spec.read_assembly(text)
    if spec.render is None and not errors:
        errors = ["no RENDER line"]
    if errors:
        raise SystemExit(f"{path}:\n  " + "\n  ".join(errors))
    for folder in (path.parent, path.parent.parent):
        assembly = folder / f"{spec.file}.SLDASM"
        if assembly.exists():
            return spec, assembly, text
    raise SystemExit(f"{spec.file}.SLDASM not found next to {path} or one folder up")


def solidworks():
    """SolidWorks by dynamic dispatch: a gen_py cache cannot change the object type under us."""
    running = pythoncom.GetActiveObject("SldWorks.Application").QueryInterface(pythoncom.IID_IDispatch)
    return win32com.client.dynamic.Dispatch(running)


def capture(sw, assembly, spec, poses, save):
    """Open the assembly, restyle it for the render, capture poses, close it without saving."""
    if method(sw, "GetOpenDocumentByName").GetOpenDocumentByName(str(assembly)) is not None:
        raise RuntimeError(f"close {assembly.name} first: this script discards its changes")
    errors, warnings = out_int(), out_int()
    model = sw.OpenDoc6(str(assembly), 2, 1, "", errors, warnings)  # assembly, silent
    if model is None:
        raise RuntimeError(f"OpenDoc6 failed: errors={errors.value}")
    title = method(model, "GetTitle").GetTitle()
    shadows = sw.GetUserPreferenceToggle(SHADOWS_TOGGLE)
    tiff = [sw.GetUserPreferenceIntegerValue(i) for i in TIFF_PREFS]
    try:
        sw.ActivateDoc3(title, False, 0, out_int())
        sw.SetUserPreferenceToggle(SHADOWS_TOGGLE, False)
        for pref, value in zip(TIFF_PREFS, (PRINT_CAPTURE, CAPTURE_DPI, PAPER_TABLOID_LANDSCAPE, SCALE_PERCENT)):
            sw.SetUserPreferenceIntegerValue(pref, value)
        render(sw, model, spec, assembly.stem, poses, save)
    finally:
        sw.SetUserPreferenceToggle(SHADOWS_TOGGLE, shadows)
        for pref, value in zip(TIFF_PREFS, tiff):
            sw.SetUserPreferenceIntegerValue(pref, value)
        sw.CloseDoc(title)


def main(argv):
    out = Path(argv.pop(argv.index("--out") + 1)).resolve() if "--out" in argv else None
    only_stills = "--stills" in argv
    argv = [a for a in argv if a not in ("--out", "--stills")]
    if len(argv) != 1:
        raise SystemExit(__doc__)
    spec, assembly, text = read_spec(Path(argv[0]).resolve())
    gif = (out or assembly.parent) / spec.render.file
    gif.parent.mkdir(parents=True, exist_ok=True)
    folder = gif.with_name(f"{gif.stem}.frames") / spec_key(text, assembly)
    turn, collapsed, explode = frame_plan(spec.render, {s[0] for s in spec.explode})
    if only_stills:
        last = max(s[0] for s in spec.explode)
        poses = {"start": collapsed, "exploded": ("explode", last, spec.render.explode_frames)}
        if spec.render.turn_frames:
            poses = {"start": collapsed, "quarter turn": ("turn", 90.0), **poses}
        wanted = list(poses.values())
    else:
        wanted = list(dict.fromkeys(turn + [collapsed] + explode))
    missing = [p for p in wanted if load_frame(folder, frame_key(p)) is None]
    print(f"{len(wanted)} distinct frames to use, {len(wanted) - len(missing)} already in {folder}")
    if missing:
        order = {"turn": 0, "explode": 1}  # a pose's capture order: collapsed turns, explode
        missing.sort(key=lambda p: order[p[0]])
        capture(solidworks(), assembly, spec, missing, lambda pose, frame: save_frame(folder, frame_key(pose), frame))
    frames = {p: load_frame(folder, frame_key(p)) for p in wanted}
    if only_stills:
        png = gif.with_name(f"{gif.stem}-stills.png")
        stills(png, spec.render, [(label, frames[p]) for label, p in poses.items()])
        print(png)
        return
    count = write_gif(gif, spec.render, [frames[p] for p in turn],
                      frames[collapsed], [frames[p] for p in explode])
    print(f"{gif}: {count} frames in the GIF, {len(wanted)} distinct, {len(missing)} rendered now, "
          f"{len(wanted) - len(missing)} reused; {gif.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])
