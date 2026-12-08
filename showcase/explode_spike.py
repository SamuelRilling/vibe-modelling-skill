"""Spike: can SolidWorks 2020 make and animate an exploded view through the API?

Opens spike/spike-asm-v1.SLDASM (block + pin with concentric, coincident and angle
mates, built with the solidworks-hjbaard MCP), then drives the running SolidWorks.
The assembly is closed without saving, so the script can be rerun.
"""
import math
from pathlib import Path

import pythoncom
import win32com.client
from PIL import Image

OUT = Path(__file__).resolve().parent / "spike"
ASM = OUT / "spike-asm-v1.SLDASM"
ANGLE_DIM = "D1@Ángulo1"  # Spanish-UI mate name
PIN = "spike-pin-v1"
BLOCK = "spike-block-v1"
AXIS_Z = 2  # AddExplodeStep2 direction index: assembly triad Z (the pin axis)


def method(obj, *names):
    """Late binding reads zero-argument methods as properties unless flagged."""
    for name in names:
        obj._FlagAsMethod(name)
    return obj


def out_int():
    return win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)


def component(model, prefix):
    for comp in method(model, "GetComponents").GetComponents(True):
        if comp.Name2.startswith(prefix):
            return comp
    raise RuntimeError(f"component {prefix} not found")


def pose(model, prefix=PIN):
    """(z of the component origin in mm, rotation about Z in degrees)."""
    m = component(model, prefix).Transform2.ArrayData
    return round(m[11] * 1000, 3), round(math.degrees(math.atan2(m[1], m[0])), 3)


def shot(model, name):
    method(model, "GraphicsRedraw2").GraphicsRedraw2()
    bmp = OUT / f"{name}.bmp"
    if not model.SaveBMP(str(bmp), 0, 0):  # 0, 0: window size, same framing as on screen
        raise RuntimeError(f"SaveBMP failed: {name}")
    Image.open(bmp).save(OUT / f"{name}.png", optimize=True)
    bmp.unlink()


def explode(model, results):
    method(model, "CreateExplodedView", "ShowExploded2", "ClearSelection2")
    config = model.ConfigurationManager.ActiveConfiguration
    method(config, "GetNumberOfExplodeSteps")

    print("CreateExplodedView ->", model.CreateExplodedView())
    view = method(model, "GetExplodedViewNames").GetExplodedViewNames()[0]
    # CreateExplodedView adds its own auto-spaced chain step, which also moves the
    # "fixed" block (about 31 mm here) while reading as distance 0. Remove it.
    method(config, "GetExplodeStep", "DeleteExplodeStep")
    while config.GetNumberOfExplodeSteps():
        auto = config.GetExplodeStep(0).Name
        if not config.DeleteExplodeStep(auto):
            raise RuntimeError(f"DeleteExplodeStep({auto!r}) failed")
        print(f"deleted automatic step {auto!r}")

    model.ClearSelection2(True)
    # AddExplodeStep2 only sees components selected with mark 1; others give error 3.
    no_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    selected = model.Extension.SelectByID2(
        f"{component(model, PIN).Name2}@{ASM.stem}", "COMPONENT", 0, 0, 0, False, 1, no_callout, 0)
    print("select pin (mark 1) ->", selected)
    error = out_int()
    # dist, dir index, reverse, angle, rot axis, reverse angle, about origin, auto space
    step = config.AddExplodeStep2(0.030, AXIS_Z, False, 0.0, -1, False, False, False, error)
    print(f"AddExplodeStep2 -> {step is not None}, error={error.value}, "
          f"steps={config.GetNumberOfExplodeSteps()}")
    model.ClearSelection2(True)
    if step is None:
        return
    model.ShowExploded2(True, view)
    z30 = pose(model)[0]
    results["explode created"] = z30 != 0
    print(f"exploded view {view!r}: pin z = {z30} mm")

    # Frame on the largest distance first so all frames share one camera.
    positions, block_z = {}, {}
    for mm in (60, 15, 30):
        step.ExplodeDistance = mm / 1000
        method(model, "ForceRebuild3").ForceRebuild3(False)
        model.ShowExploded2(False, view)
        model.ShowExploded2(True, view)
        if mm == 60:
            method(model, "ViewZoomtofit2").ViewZoomtofit2()
        positions[mm] = pose(model)[0]
        block_z[mm] = pose(model, BLOCK)[0]
        print(f"ExplodeDistance = {mm} mm -> reads {step.ExplodeDistance * 1000:.3f}, "
              f"pin z = {positions[mm]} mm, block z = {block_z[mm]} mm")
        shot(model, f"exploded-{mm}mm")
    results["step distance editable"] = all(
        abs(positions[mm] - mm) < 0.01 and abs(block_z[mm]) < 0.01 for mm in positions)
    model.ShowExploded2(False, view)
    shot(model, "collapsed")  # same camera as the exploded frames


def turn(model, results):
    dim = model.Parameter(ANGLE_DIM)
    if dim is None:
        raise RuntimeError(f"dimension {ANGLE_DIM} not found")
    turned = []
    for deg in (30, 75, 120):
        dim.SystemValue = math.radians(deg)
        method(model, "ForceRebuild3").ForceRebuild3(False)
        actual = pose(model)[1]
        turned.append(abs(abs(actual) - deg) < 0.01)
        print(f"{ANGLE_DIM} = {deg} deg -> pin rotation {actual} deg")
        shot(model, f"angle-{deg}deg")
    results["angle mate steppable"] = all(turned)


def main():
    sw = win32com.client.GetActiveObject("SldWorks.Application")
    errors, warnings = out_int(), out_int()
    model = sw.OpenDoc6(str(ASM), 2, 1, "", errors, warnings)  # assembly, silent
    if model is None:
        raise RuntimeError(f"OpenDoc6 failed: errors={errors.value}")
    title = method(model, "GetTitle").GetTitle()
    results = dict.fromkeys(("explode created", "step distance editable", "angle mate steppable"), False)
    try:
        sw.ActivateDoc3(title, False, 0, out_int())
        method(model, "ShowNamedView2").ShowNamedView2("", 7)  # isometric
        method(model, "ViewZoomtofit2").ViewZoomtofit2()
        for test in (explode, turn):
            try:
                test(model, results)
            except Exception as exc:  # a failed API call is a "no", not a crash
                print(f"{test.__name__} failed: {exc!r}")
    finally:
        for name, ok in results.items():
            print(f"{name}: {'yes' if ok else 'no'}")
        sw.CloseDoc(title)


if __name__ == "__main__":
    main()
