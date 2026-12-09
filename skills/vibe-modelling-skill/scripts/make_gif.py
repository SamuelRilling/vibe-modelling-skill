"""Render an assembly GIF: one turn of the driver, then explode, hold, collapse.

    python showcase/make_gif.py [showcase/engine/gif.json]

The JSON names the assembly, the GIF, the driving angle-mate dimension, the explode
steps ([component, "+x".."-z", mm]) and each component's [r, g, b, transparency] (0..1);
components are keyed by name without the "-vN-1" suffix. Paths are relative to the JSON.

Needs a running SolidWorks (made on 2020, Spanish UI) and Pillow. The assembly must
not be open already: it is opened here, restyled for the render and closed without saving.
"""
import json
import math
import struct
import sys
import tempfile
from pathlib import Path

import pythoncom
import win32com.client
from PIL import Image, ImageChops

from explode_spike import method, out_int

CONFIG = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "engine" / "gif.json"
SETUP = json.loads(CONFIG.read_text(encoding="utf-8"))
ASM = CONFIG.parent / SETUP["assembly"]
GIF = CONFIG.parent / SETUP["gif"]
DRIVER_DIM = SETUP["driver"]
AXES = {"x": 0, "y": 1, "z": 2}
STEPS = [(part, AXES[axis[1]], mm if axis[0] == "+" else -mm) for part, axis, mm in SETUP["explode"]]
COLOURS = SETUP["colours"]

SPIN_FRAMES, EXPLODE_FRAMES = 36, 15
FRAME_MS, HOLD_MS = 70, 1000
WIDTH, HEIGHT = 800, 1000
MARGIN = 1.08  # canvas around the largest extent of the model

# Look. The default document scene draws an image backdrop with a horizon and floor,
# "shadows in shaded mode" streaks the floor, edges outline every fin through a
# transparent body, and the default lights all sit beside or behind the view, so faces
# turned to the camera get only the 0.3 ambient and render near-black.
SHADOWS_TOGGLE = 131  # swDisplayShadowsInShadedMode: user preferences, restored after
ANTIALIASING, FULL_SCENE = 445, 3  # swSystemOptionDisplayAntiAliasing: the default smooths edges only
SHADED = 4  # swViewDisplayMode_Shaded, without edges
WHITE = 0xFFFFFF
AMBIENT, KEY, FILL = 0.3, 0.7, 0.25  # light intensities
KEY_DIRECTION = (4, 6, 5)  # view coordinates: from the upper right, in front


def components(model):
    """By name without the "-vN-1" suffix, e.g. engine-block."""
    return {c.Name2.rsplit("-", 2)[0]: c for c in method(model, "GetComponents").GetComponents(True)}


def origins(model):
    """Component origins in mm."""
    return {name: [v * 1000 for v in c.Transform2.ArrayData[9:12]]
            for name, c in components(model).items()}


def colour(model):
    """Override each component's appearance, so nothing depends on the saved files."""
    for name, comp in components(model).items():
        red, green, blue, transparency = COLOURS[name]
        # R, G, B, ambient, diffuse, specular, shininess, transparency, emission
        values = [red, green, blue, 1, 1, 0.4, 0.35, transparency, 0]
        comp.MaterialPropertyValues = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, values)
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
        model._oleobj_.Invoke(put, 0, pythoncom.DISPATCH_PROPERTYPUT, 0, i,
                              win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, values))
    if not keyed:
        raise RuntimeError("no directional light to use as key")


def stage(model):
    """Plain white background, no edges, new lights: all in the document, discarded on close."""
    scene = method(model.ConfigurationManager.ActiveConfiguration, "GetScene").GetScene()
    scene.BackgroundType = 1  # swBackgroundType_Plain
    scene.BackgroundTopGradientColor = WHITE  # the plain colour
    model.ActiveView.DisplayMode = SHADED
    light(model)


def select(model, names):
    method(model, "ClearSelection2").ClearSelection2(True)
    comps = components(model)
    no_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    for i, name in enumerate(names):
        # mark 1: AddExplodeStep2 ignores components selected any other way
        if not model.Extension.SelectByID2(f"{comps[name].Name2}@{ASM.stem}", "COMPONENT",
                                           0, 0, 0, i > 0, 1, no_callout, 0):
            raise RuntimeError(f"cannot select {name}")


def add_explode_view(model):
    method(model, "CreateExplodedView", "ShowExploded2")
    config = model.ConfigurationManager.ActiveConfiguration
    method(config, "GetNumberOfExplodeSteps", "GetExplodeStep", "DeleteExplodeStep")
    model.CreateExplodedView()
    view = method(model, "GetExplodedViewNames").GetExplodedViewNames()[0]
    while config.GetNumberOfExplodeSteps():  # the automatic chain step moves the block
        if not config.DeleteExplodeStep(config.GetExplodeStep(0).Name):
            raise RuntimeError("cannot delete the automatic explode step")
    steps = []
    for name, axis, mm in STEPS:
        select(model, [name])
        error = out_int()
        step = config.AddExplodeStep2(abs(mm) / 1000, axis, mm < 0, 0.0, -1, False, False, False, error)
        if step is None:
            raise RuntimeError(f"AddExplodeStep2 {name}: error {error.value}")
        steps.append((step, abs(mm)))
    method(model, "ClearSelection2").ClearSelection2(True)
    return view, steps


def show_exploded(model, view, steps, fraction):
    for step, mm in steps:
        step.ExplodeDistance = mm * fraction / 1000
    method(model, "ForceRebuild3").ForceRebuild3(False)
    model.ShowExploded2(False, view)
    if fraction:
        model.ShowExploded2(True, view)


def check_explode(before, after):
    for name, start in before.items():
        want = list(start)
        for part, axis, mm in STEPS:
            if part == name:
                want[axis] += mm
        if math.dist(want, after[name]) > 0.01:
            raise RuntimeError(f"exploded {name} at {after[name]}, expected {want}")


def grab(model, folder):
    """The view at window resolution: a larger SaveBMP size only enlarges the pixels."""
    method(model, "GraphicsRedraw2").GraphicsRedraw2()
    bmp = folder / "frame.bmp"
    if not model.SaveBMP(str(bmp), 0, 0):
        raise RuntimeError("SaveBMP failed")
    with Image.open(bmp) as image:
        return image.convert("RGB")


def trim(frame):
    """(box, image) of what differs from the white background."""
    empty = Image.new("RGB", frame.size, "white")
    box = ImageChops.difference(frame, empty).convert("L").point(lambda v: 255 * (v > 12)).getbbox()
    return box, frame.crop(box)


def crop_box(frames):
    """One box around all trimmed frames, at WIDTH:HEIGHT."""
    boxes = [box for box, _ in frames]
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
    height = max(bottom - top, (right - left) * HEIGHT / WIDTH) * MARGIN
    width = height * WIDTH / HEIGHT
    cx, cy = (left + right) / 2, (top + bottom) / 2
    return cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2


def place(frame, box):
    """The trimmed frame on white, cropped to box and scaled to WIDTH × HEIGHT."""
    (left, top, right, bottom), (x, y) = (round(v) for v in box), frame[0][:2]
    canvas = Image.new("RGB", (right - left, bottom - top), "white")
    canvas.paste(frame[1], (x - left, y - top))
    return canvas.resize((WIDTH, HEIGHT), Image.LANCZOS)


def render(model, folder):
    method(model, "ShowNamedView2").ShowNamedView2("", 7)  # isometric
    stage(model)
    colour(model)
    dim = model.Parameter(DRIVER_DIM)
    if dim is None:
        raise RuntimeError(f"dimension {DRIVER_DIM} not found")
    home = origins(model)
    view, steps = add_explode_view(model)

    # The camera is set once, on the fully exploded state, and never moved again.
    show_exploded(model, view, steps, 1)
    check_explode(home, origins(model))
    method(model, "ViewZoomtofit2").ViewZoomtofit2()

    explode = []
    for i in range(1, EXPLODE_FRAMES + 1):
        show_exploded(model, view, steps, i / EXPLODE_FRAMES)
        explode.append(trim(grab(model, folder)))
    check_explode(home, origins(model))
    show_exploded(model, view, steps, 0)

    spin = []
    for i in range(SPIN_FRAMES):
        dim.SystemValue = math.radians(i * 360 / SPIN_FRAMES)
        method(model, "ForceRebuild3").ForceRebuild3(False)
        spin.append(trim(grab(model, folder)))
    return spin, explode


def write_gif(spin, explode):
    # The spin fills the frame; the crop then widens with the explode. Parts move linearly and
    # the view is parallel, so the box interpolated between the two ends holds every frame.
    near, far = crop_box(spin), crop_box(spin + explode)
    spin = [place(f, near) for f in spin]
    explode = [place(f, [a + (b - a) * (i + 1) / len(explode) for a, b in zip(near, far)])
               for i, f in enumerate(explode)]
    # One palette for every frame, so colours do not flicker.
    sample = [spin[0], spin[len(spin) // 4], explode[-1]]
    mosaic = Image.new("RGB", (WIDTH * len(sample), HEIGHT))
    for i, frame in enumerate(sample):
        mosaic.paste(frame, (i * WIDTH, 0))
    palette = mosaic.quantize(256)
    spin, explode = ([f.quantize(palette=palette, dither=Image.Dither.NONE) for f in group]
                     for group in (spin, explode))
    start = spin[0]  # crank at 0 deg, collapsed
    frames = spin + [start] + explode + explode[-2::-1]
    durations = [FRAME_MS] * len(frames)
    durations[len(spin) + len(explode)] = HOLD_MS  # the fully exploded frame
    frames[0].save(GIF, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)


def main():
    sw = win32com.client.GetActiveObject("SldWorks.Application")
    if method(sw, "GetOpenDocumentByName").GetOpenDocumentByName(str(ASM)) is not None:
        raise RuntimeError(f"close {ASM.name} first: this script discards its changes")
    errors, warnings = out_int(), out_int()
    model = sw.OpenDoc6(str(ASM), 2, 1, "", errors, warnings)  # assembly, silent
    if model is None:
        raise RuntimeError(f"OpenDoc6 failed: errors={errors.value}")
    title = method(model, "GetTitle").GetTitle()
    shadows = sw.GetUserPreferenceToggle(SHADOWS_TOGGLE)
    antialiasing = sw.GetUserPreferenceIntegerValue(ANTIALIASING)
    try:
        sw.ActivateDoc3(title, False, 0, out_int())
        sw.SetUserPreferenceToggle(SHADOWS_TOGGLE, False)
        sw.SetUserPreferenceIntegerValue(ANTIALIASING, FULL_SCENE)
        with tempfile.TemporaryDirectory() as folder:
            spin, explode = render(model, Path(folder))
    finally:
        sw.SetUserPreferenceToggle(SHADOWS_TOGGLE, shadows)
        sw.SetUserPreferenceIntegerValue(ANTIALIASING, antialiasing)
        sw.CloseDoc(title)
    write_gif(spin, explode)
    print(f"{GIF.name}: {len(spin) + len(explode)} frames rendered, {GIF.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
