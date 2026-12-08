"""Render engine/engine.gif: one crank revolution, then explode, hold, collapse.

Needs a running SolidWorks (made on 2020, Spanish UI) and Pillow. The assembly must
not be open already: it is opened here and closed without saving.
"""
import math
import tempfile
from pathlib import Path

import pythoncom
import win32com.client
from PIL import Image, ImageChops

from explode_spike import method, out_int

ENGINE = Path(__file__).resolve().parent / "engine"
ASM = ENGINE / "engine-assembly-v2.SLDASM"
GIF = ENGINE / "engine.gif"
DRIVER_DIM = "D1@Ángulo1"  # Spanish-UI mate name

SPIN_FRAMES, EXPLODE_FRAMES = 36, 15
FRAME_MS, HOLD_MS = 70, 1000
WIDTH, HEIGHT = 800, 1000
MARGIN = 1.06  # canvas around the largest extent of the model

# The spec's EXPLODE line: (part, axis index 0=X 1=Y 2=Z, signed distance in mm)
STEPS = [("piston", 1, 100), ("wrist-pin", 1, 100), ("wrist-pin", 2, 40),
         ("conrod", 2, 50), ("crankshaft", 2, 30), ("flywheel", 2, -40)]

# Component appearance overrides: (red, green, blue, transparency), all 0..1
COLOURS = {"block": (0.76, 0.79, 0.82, 0.6), "crankshaft": (0.60, 0.63, 0.67, 0),
           "flywheel": (0.34, 0.30, 0.28, 0), "conrod": (0.45, 0.65, 0.85, 0),
           "piston": (0.96, 0.95, 0.92, 0), "wrist-pin": (0.98, 0.74, 0.36, 0)}


def components(model):
    return {c.Name2.rsplit("-", 2)[0].removeprefix("engine-"): c
            for c in method(model, "GetComponents").GetComponents(True)}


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


def grab(model, folder, size=(0, 0)):
    method(model, "GraphicsRedraw2").GraphicsRedraw2()
    bmp = folder / "frame.bmp"
    if not model.SaveBMP(str(bmp), *size):  # 0, 0: window size
        raise RuntimeError("SaveBMP failed")
    with Image.open(bmp) as image:
        return image.convert("RGB")


def crop_box(frames, background):
    """One box for all frames: the union of what differs from the empty view, at WIDTH:HEIGHT."""
    boxes = [ImageChops.difference(f, background).convert("L").point(lambda v: 255 * (v > 12)).getbbox()
             for f in frames]
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
    height = max(bottom - top, (right - left) * HEIGHT / WIDTH) * MARGIN
    width = height * WIDTH / HEIGHT
    cx, cy = (left + right) / 2, (top + bottom) / 2
    return tuple(round(v) for v in (cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2))


def render(model, folder):
    method(model, "ShowNamedView2").ShowNamedView2("", 7)  # isometric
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
    window = grab(model, folder).size
    size = (window[0] * 2, window[1] * 2)

    select(model, list(components(model)))
    method(model, "HideComponent2").HideComponent2()
    background = grab(model, folder, size)
    select(model, list(components(model)))
    method(model, "ShowComponent2").ShowComponent2()
    method(model, "ClearSelection2").ClearSelection2(True)

    explode = []
    for i in range(1, EXPLODE_FRAMES + 1):
        show_exploded(model, view, steps, i / EXPLODE_FRAMES)
        explode.append(grab(model, folder, size))
    check_explode(home, origins(model))
    show_exploded(model, view, steps, 0)

    spin = []
    for i in range(SPIN_FRAMES):
        dim.SystemValue = math.radians(i * 360 / SPIN_FRAMES)
        method(model, "ForceRebuild3").ForceRebuild3(False)
        spin.append(grab(model, folder, size))
    return spin, explode, background


def write_gif(spin, explode, background):
    box = crop_box(spin + explode, background)
    spin, explode = ([f.crop(box).resize((WIDTH, HEIGHT), Image.LANCZOS) for f in group]
                     for group in (spin, explode))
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
    try:
        sw.ActivateDoc3(title, False, 0, out_int())
        with tempfile.TemporaryDirectory() as folder:
            spin, explode, background = render(model, Path(folder))
    finally:
        sw.CloseDoc(title)
    write_gif(spin, explode, background)
    print(f"{GIF.name}: {len(spin) + len(explode)} frames rendered, {GIF.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
