#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2,<2", "jsonschema", "pillow", "pywin32; sys_platform == 'win32'"]
# ///
"""Build SolidWorks parts from Python part files, and the assembly of a text spec, in one command.

    uv run build.py <project>-<part>-v<n>.py ... <project>-<name>-v<n>.assembly.txt

A part file holds parameters, then calls to the solidworks-mcp tools by name
(`add_plane(base="top", offset_mm=-2.8, name="Base plane")`). The calls only record
steps. `expect(bodies=, bbox=, volume=)` is a step too: bbox ((xmin, xmax), (ymin, ymax),
(zmin, zmax)) in model mm, 0.02 mm; volume in mm3, 0.1 %. `edges=` of add_chamfer and
add_fillet also takes a dict (or a list of dicts) of list_edges filters (feature, within_mm,
min_length_mm), turned into indices when the step runs. `import params` finds params.py next
to the file. The names params.py lists in INTERFACES = [...] become global variables of the assembly:
a number made from them (`bore_d / 2`, also in params.py itself) carries its expression, and the
sketch dimension or `*_mm` argument it sets is driven by an assembly equation on them.

1. Dry pass, no SolidWorks: every call is checked against the tool list the server reports, every material name
   against the server's list; all mistakes of all files come back together, each with the right signature.
   Then nothing is built while SolidWorks has a file of the same name open from another folder.
2. Build: new_part, the steps, save as <file>.SLDPRT next to the part file, close. Saved only
   when every step and expect passes. export and make_drawing run after the save (their relative
   paths start at the part file's folder); one that fails is reported, the SLDPRT stays. A failed part does not stop the others.
3. parts.png next to the first file: a picture and the name of every part built in this call.
4. Assembly spec: the SLDPRTs next to it are inserted at their PLACED poses (DRIVER 0°), every mate
   is checked there (0.01 mm) and then made, the DRIVER is turned to each angle EXPECT lists, with
   interference and origins measured. Saved next to the spec only when all of it holds.
5. With RENDER, make_gif.py renders the GIF and its stills sheet from the assembly that stands.
A part or assembly whose sources did not change since its build is skipped. A file that was changed in
SolidWorks since, or that this script did not save, is left alone: .build.json next to the files has a
hash of each file it saved.
"""
import ast
import asyncio
import difflib
import json
import operator
import os
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
import types
from dataclasses import replace
from pathlib import Path

from jsonschema import Draft202012Validator
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import lint_spec
import mates
from saved import digest, record, remember, standing

SERVER = "solidworks-mcp"
LIFECYCLE = {"get_status", "new_part", "save_part", "close_part", "new_assembly", "open_part",
             "open_assembly", "save_assembly", "activate_document", "list_documents"}
BBOX_TOL, VOLUME_TOL = 0.02, 0.001
EDGE_TOOLS = {"add_chamfer", "add_fillet"}
AFTER_SAVE = {"export", "make_drawing"}  # files made from the saved part


def material_names():
    """{lower-case name: name} of the materials the server knows, from its package; None when that is not found."""
    homes = [Path(shutil.which(SERVER)).resolve().parent.parent]  # installed with pip: <home>/Scripts or bin
    asked = subprocess.run(["uv", "tool", "dir"], capture_output=True, text=True, encoding="utf-8")
    homes += [Path(asked.stdout.strip()) / SERVER] if asked.returncode == 0 else []
    for home in homes:
        for packages in (home / "Lib" / "site-packages", *home.glob("lib/python*/site-packages")):
            file = packages / "solidworks_mcp" / "material_ids.json"
            if file.is_file():
                return {n.lower(): n for n in json.loads(file.read_text(encoding="utf-8"))}
    return None


def signature(name, schema):
    req = set(schema.get("required", []))
    parts = []
    for k, p in schema.get("properties", {}).items():
        t = p.get("type") or "/".join(x.get("type", "?") for x in p.get("anyOf", []) if x.get("type") != "null")
        d = "" if k in req else f"={p['default']!r}" if "default" in p else "=None"
        parts.append(f"{k}: {t}{d}")
    return f"{name}({', '.join(parts)})"


class Size(float):
    """A number made from interface sizes: its value and the SolidWorks expression that makes it."""

    def __new__(cls, value, expr):
        self = super().__new__(cls, value)
        self.expr = expr
        return self


def expression(x):
    return x.expr if isinstance(x, Size) else repr(x)


def _operator(sym, fn, flip):
    def apply(a, b):
        if not isinstance(b, (int, float)):
            return NotImplemented
        x, y = (b, a) if flip else (a, b)
        return Size(fn(float(x), float(y)), f"({expression(x)} {sym} {expression(y)})")
    return apply


for _name, _sym in (("add", "+"), ("sub", "-"), ("mul", "*"), ("truediv", "/")):
    setattr(Size, f"__{_name}__", _operator(_sym, getattr(operator, _name), False))
    setattr(Size, f"__r{_name}__", _operator(_sym, getattr(operator, _name), True))
Size.__neg__ = lambda a: Size(-float(a), f"(-{a.expr})")


def load_params(path):
    """params.py as a module; each name in its INTERFACES = [...] is a Size, so what params.py makes from it is too."""
    tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
    listed = [s.value for s in tree.body if isinstance(s, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id == "INTERFACES" for t in s.targets)]
    names = set(ast.literal_eval(listed[0])) if listed else set()

    def sized(target, value):
        if isinstance(target, ast.Name) and target.id in names:
            return ast.Call(ast.Name("_Size", ast.Load()), [value, ast.Constant(f'"{target.id}"')], [])
        if isinstance(target, ast.Tuple) and isinstance(value, ast.Tuple) and len(target.elts) == len(value.elts):
            return ast.Tuple([sized(t, v) for t, v in zip(target.elts, value.elts)], ast.Load())
        return value

    for s in tree.body:
        if isinstance(s, ast.Assign) and len(s.targets) == 1:
            s.value = sized(s.targets[0], s.value)
    module = types.ModuleType("params")
    module.__file__, module._Size = str(path), Size
    exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), module.__dict__)
    return module


def ties_of(args, dims, values):
    """{dimension: expression} for the dimensions a step made from a Size: a sketch point's x{i}/y{i}
    (2D profile_mm or points_mm) or the `<role>_mm` argument. A dimension that does not hold the value is an error."""
    points = args.get("profile_mm") or args.get("points_mm") or []
    out = {}
    for role, dim in dims.items():
        m = re.fullmatch(r"([xy])(\d+)", role)
        if m:
            i = int(m[2])
            v = points[i]["xy".index(m[1])] if i < len(points) and len(points[i]) == 2 else None
        else:
            v = args.get(f"{role}_mm")
        if not isinstance(v, Size):
            continue
        if abs(abs(v) - values[dim]) > 1e-6:
            raise RuntimeError(f"{dim} is {values[dim]}, not |{v.expr}| = {abs(v)}: cannot drive it from the interfaces")
        out[dim] = v.expr if v > 0 else f"-{v.expr}"
    return out


def has_size(v):
    if isinstance(v, (list, tuple)):
        return any(map(has_size, v))
    return isinstance(v, Size)


def equations(sizes, ties, components):
    """The assembly's global variables, and an equation for each tied dimension of each component."""
    out = [f'"{n}" = {v!r}' for n, v in sizes.items()]
    for c in components:
        out += [f'"{dim}@{c["name"]}.Part" = {expr}' for dim, expr in ties.get(os.path.normcase(c["path"]), {}).items()]
    return out


def plain(v):
    if isinstance(v, Size):
        return float(v)
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    return v


class Names(dict):
    """Globals of a part file: any unknown name becomes a stub that reports itself when called."""

    def __init__(self, path, tools, steps, errors, materials):
        super().__init__(__builtins__=__builtins__, __name__="part", __file__=str(path))
        self.path, self.tools, self.steps, self.errors, self.materials = path, tools, steps, errors, materials
        self["expect"] = lambda **kw: self.record("expect", (), kw)

    def where(self):
        f = [s for s in traceback.extract_stack() if s.filename == str(self.path)]
        return f[-1].lineno if f else 0

    def record(self, name, args, kw):
        line = self.where()
        if name == "expect":
            bad = set(kw) - {"bodies", "bbox", "volume"}
            if bad or not kw:
                self.errors.append(f"line {line}: expect takes bodies=, bbox=, volume= (got {sorted(bad) or 'nothing'})")
            else:
                self.steps.append((name, line, kw))
            return
        schema = self.tools[name]
        props = list(schema.get("properties", {}))
        if len(args) > len(props):
            self.errors.append(f"line {line}: {name} takes at most {len(props)} arguments · {signature(name, schema)}")
            return
        kw = {**dict(zip(props, args)), **kw}
        shown = plain(kw)
        if name in EDGE_TOOLS and isinstance(kw.get("edges"), (dict, list)) and not isinstance(kw["edges"], str):
            self.check_filters(name, line, kw["edges"])
            shown = {**shown, "edges": "all"}
        msgs = [f"unknown argument {k!r}" for k in shown if k not in props]
        msgs += [e.message for e in Draft202012Validator(schema).iter_errors(shown)]
        if msgs:
            self.errors.append(f"line {line}: {'; '.join(msgs)} · {signature(name, schema)}")
        elif name == "set_material":
            self.check_material(line, kw)
        self.steps.append((name, line, kw))  # Sizes kept: build_part ties their dimensions

    def check_material(self, line, kw):
        """A name from another database, or of a material made here from its density, is not the server's to know."""
        name = kw["name"]
        if self.materials is None or kw.get("database") or kw.get("density_kg_m3") is not None or name.strip().lower() in self.materials:
            return
        near = [self.materials[n] for n in difflib.get_close_matches(name.lower(), self.materials, 5)]
        self.errors.append(f"line {line}: SolidWorks has no material {name!r}" + (f" · close names: {', '.join(near)}" if near else ""))

    def check_filters(self, name, line, edges):
        schema = self.tools["list_edges"]
        for f in edges if isinstance(edges, list) else [edges]:
            if not isinstance(f, dict):
                self.errors.append(f"line {line}: {name} edges list holds dicts only · {signature('list_edges', schema)}")
                continue
            for e in Draft202012Validator(schema).iter_errors(plain(f)):
                self.errors.append(f"line {line}: edges filter: {e.message} · {signature('list_edges', schema)}")

    def __missing__(self, key):
        if key in self.tools and key not in LIFECYCLE:
            return lambda *a, **kw: self.record(key, a, kw)
        if key in LIFECYCLE:
            def refuse(*a, **kw):
                self.errors.append(f"line {self.where()}: {key} is done by build.py, leave it out")
            return refuse
        if hasattr(__builtins__, key) if not isinstance(__builtins__, dict) else key in __builtins__:
            raise KeyError(key)

        def unknown(*a, **kw):
            near = difflib.get_close_matches(key, list(self.tools), 2, 0.75)
            self.errors.append(f"line {self.where()}: unknown tool or name {key!r}"
                               + (f" · did you mean {', '.join(signature(n, self.tools[n]) for n in near)}" if near else ""))
        return unknown


def load(path, tools, materials=None):
    """Run a part file; return (steps, errors). Without materials their names are not checked."""
    steps, errors = [], []
    names = Names(path, tools, steps, errors, materials)
    sys.path.insert(0, str(path.parent))
    try:
        if (path.parent / "params.py").exists():
            sys.modules["params"] = load_params(path.parent / "params.py")
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), names)
    except Exception as e:
        tb = [s for s in traceback.extract_tb(e.__traceback__) if s.filename == str(path)]
        errors.append(f"line {tb[-1].lineno if tb else '?'}: {type(e).__name__}: {e}")
    finally:
        sys.path.remove(str(path.parent))
        sys.modules.pop("params", None)
    if not steps and not errors:
        errors.append("no steps")
    return steps, errors


async def call(session, name, args):
    res = await session.call_tool(name, args)
    text = res.content[0].text if res.content else "{}"
    try:
        out = json.loads(text)
    except ValueError:
        out = {"ok": False, "error": text}
    if res.isError:
        out = {"ok": False, "error": text}
    return out


async def resolve_edges(session, spec):
    idx = set()
    for f in spec if isinstance(spec, list) else [spec]:
        r = await call(session, "list_edges", f)
        if not r.get("ok"):
            raise RuntimeError(f"list_edges {f}: {r.get('error')}")
        found = [e["index"] for e in r["edges"]]
        if not found:
            raise RuntimeError(f"no edge matches {f}")
        idx.update(found)
    return ",".join(map(str, sorted(idx)))


def short(args):
    return ", ".join(f"{k}={json.dumps(v)}" for k, v in args.items())[:160]


async def check_expect(session, kw):
    out = []
    mp = (await call(session, "get_mass_properties", {})).get("mass_properties", {})
    if "bodies" in kw:
        n = (await call(session, "list_bodies", {})).get("count")
        if n != kw["bodies"]:
            out.append(f"bodies {n}, expected {kw['bodies']}")
    if "bbox" in kw:
        b = mp["bounding_box_mm"]
        for ax, (lo, hi), mn, mx in zip("XYZ", kw["bbox"], b["min_mm"], b["max_mm"]):
            if abs(lo - mn) > BBOX_TOL or abs(hi - mx) > BBOX_TOL:
                out.append(f"bbox {ax} {mn:.3f}..{mx:.3f}, expected {lo}..{hi}")
    if "volume" in kw:
        v = mp["volume_mm3"]
        if abs(v - kw["volume"]) > VOLUME_TOL * kw["volume"]:
            out.append(f"volume {v:.1f}, expected {kw['volume']} ({(v / kw['volume'] - 1) * 100:+.2f} %)")
    return out


async def faces_report(session):
    r = await call(session, "list_faces", {})
    cyl, flat = [], []
    for f in r.get("faces", []):
        c = f["center_mm"]
        if "cylinder" in f:
            y = f["cylinder"]
            cyl.append(f"#{f['index']} r{y['radius_mm']} axis{tuple(y['axis'])} at{tuple(y['point_mm'])}")
        elif f["type"] == "planar":
            flat.append(f"#{f['index']} n{tuple(f['normal'])} c{tuple(c)} A{f['area_mm2']}")
    return cyl, flat


async def build_part(session, path, steps, shot, ties):
    """Return (report lines, none on PASS; whether the SLDPRT was saved);
    ties gets the dimensions made from interface sizes."""
    r = await call(session, "new_part", {})
    if not r.get("ok"):
        return [f"new_part: {r.get('error')}"], False
    fails, vols, vol, saved = [], [], None, False
    extras = []
    try:
        for i, (name, line, args) in enumerate(steps, 1):
            if name == "expect":
                fails += [f"step {i} line {line} expect: {m}" for m in await check_expect(session, args)]
                continue
            if name in AFTER_SAVE:
                extras.append((i, name, line, args))
                continue
            try:
                if name in EDGE_TOOLS and isinstance(args.get("edges"), (dict, list)):
                    args = {**args, "edges": await resolve_edges(session, args["edges"])}
                r = await call(session, name, plain(args))
                if not r.get("ok"):
                    raise RuntimeError(r.get("error"))
                if has_size(list(args.values())) and r.get("dimensions"):
                    listed = (await call(session, "list_dimensions", {}))["dimensions"]
                    ties.update(ties_of(args, r["dimensions"], {d["name"]: d["value"] for d in listed}))
            except Exception as e:
                fails.append(f"step {i} line {line} {name}({short(args)}): {e}")
                break
            vol = r.get("mass_properties", {}).get("volume_mm3", vol)
            vols.append(f"{i} {name} {vol:.1f}" if vol is not None else f"{i} {name} -")
        if not fails:
            r = await call(session, "save_part", {"path": str(path.with_suffix(".SLDPRT"))})
            saved = bool(r.get("ok"))
            if not saved:
                fails.append(f"save_part: {r.get('error')}")
        if (await call(session, "screenshot", {"path": shot})).get("ok") is not True:
            shot = None
        if fails:
            cyl, flat = await faces_report(session)
            fails += ["volume after each step (mm3): " + " | ".join(vols), "cylinders: " + "; ".join(cyl),
                      "flat faces: " + "; ".join(flat)]
        if extras and saved:  # a drawing of the part as built has no dimensions; reopened from disk it has
            await call(session, "close_part", {"save": False})
            await call(session, "open_part", {"path": str(path.with_suffix(".SLDPRT"))})
        for i, name, line, args in extras if saved else []:
            args = {**plain(args), "path": str(path.parent / args["path"])}
            r = await call(session, name, args)
            if not r.get("ok"):
                fails.append(f"step {i} line {line} {name}({short(args)}): {r.get('error')}")
    finally:
        await call(session, "close_part", {"save": False})
    return fails, saved


def parts_picture(items, out):
    from PIL import Image, ImageDraw
    cell, label = 420, 28
    thumbs = []
    for name, shot in items:
        im = Image.open(shot).convert("RGB")
        im.thumbnail((cell, cell))
        thumbs.append((name, im))
    high = max(im.height for _, im in thumbs)
    cols = min(4, len(thumbs))
    rows = -(-len(thumbs) // cols)
    sheet = Image.new("RGB", (cols * cell, rows * (high + label)), "white")
    draw = ImageDraw.Draw(sheet)
    for n, (name, im) in enumerate(thumbs):
        x, y = n % cols * cell, n // cols * (high + label)
        sheet.paste(im, (x + (cell - im.width) // 2, y + label))
        draw.text((x + 8, y + 8), name, fill="black")
    sheet.save(out)


KEPT = "left alone. To build it anyway, raise the version or move the file away"


def part_sources(path):
    return [q for q in (path, path.parent / "params.py") if q.exists()]


async def open_files(session):
    documents = (await call(session, "list_documents", {})).get("documents", [])
    return {os.path.normcase(d["path"]): d["path"] for d in documents if d["path"]}


def name_clashes(files, opened):
    """SolidWorks holds one document per file name: another folder's stands in for ours, or stops the insert.
    opened: {normcase path: path} of the open documents."""
    by_name = {os.path.basename(key): path for key, path in opened.items()}
    return [f"{f.name} is open in SolidWorks from another folder, {by_name[os.path.normcase(f.name)]}: close it first"
            f" (this build needs {f})" for f in files
            if os.path.normcase(f.name) in by_name and os.path.normcase(f) not in opened]


async def build_parts(session, paths, loaded):
    """Build the parts that changed; return how many failed."""
    shots, failed = [], 0
    tmp = tempfile.mkdtemp()
    for p in paths:
        out = p.with_suffix(".SLDPRT")
        source = digest(*(q.read_bytes() for q in part_sources(p)))
        state, why = standing(out, source, max(q.stat().st_mtime for q in part_sources(p)))
        if state != "build":
            print(f"SKIP {p.name} (up to date)" if state == "skip" else f"KEPT {out.name}: {why}, {KEPT}")
            continue
        shot = os.path.join(tmp, p.stem + ".png")
        ties, saved = {}, False
        try:
            if os.path.normcase(out) in await open_files(session):
                report = [f"{out.name} is open in SolidWorks: close it first"]
            else:
                report, saved = await build_part(session, p, loaded[p], shot, ties)
        except Exception as e:
            report = [f"{type(e).__name__}: {e}"]
        if os.path.exists(shot):
            shots.append((p.stem, shot))
        if report:
            failed += 1
            print(f"FAIL {p.name}")
            print("\n".join("  " + l for l in report))
        else:
            print(f"PASS {p.name}")
        if saved:  # a failed export or drawing: the part is ours, but the next run builds it again
            remember(out, "" if report else source, ties)
        sys.stdout.flush()
    if shots:
        out = paths[0].parent / "parts.png"
        parts_picture(shots, out)
        print(f"pictures: {out}")
    shutil.rmtree(tmp, ignore_errors=True)
    return failed


async def build_assembly(session, sw, spec, plan):
    """Build, check and save the assembly; return whether it stands (built now or up to date)."""
    import assembly
    out = spec.parent / f"{plan.assembly.file}.SLDASM"
    files, errors = assembly.part_files(plan.assembly, spec.parent)
    busy = await open_files(session)
    errors += [f"{f.name} is open in SolidWorks: close it first" for f in sorted({out, *files.values()})
               if os.path.normcase(f) in busy]
    if errors:
        print(f"FAIL {spec.name}\n  " + "\n  ".join(errors))
        return False
    looks = {"explode": (), "colours": {}, "render": None}  # read by make_gif.py only
    ties = {os.path.normcase(f): record(f.with_suffix(".SLDPRT")).get("ties", {}) for f in files.values()}
    ties = {f: t for f, t in ties.items() if t}
    params = spec.parent / "params.py"
    module = load_params(params) if ties and params.exists() else None
    sizes = {n: float(getattr(module, n)) for n in getattr(module, "INTERFACES", [])}
    source = digest(repr(replace(plan, assembly=replace(plan.assembly, **looks))).encode(),
                    *(files[i].read_bytes() for i in plan.assembly.components),
                    *([repr((sizes, sorted(ties.items()))).encode()] if ties else []))
    state, why = standing(out, source, float("inf"))
    if state != "build":
        print(f"SKIP {spec.name} (up to date)" if state == "skip" else f"KEPT {out.name}: {why}, {KEPT}")
        return state == "skip"
    try:
        fails, notes = await assembly.build(lambda name, args: call(session, name, args), sw, plan, files, out,
                                            (lambda components: equations(sizes, ties, components)) if ties else None)
    except Exception as e:
        fails, notes = [f"{type(e).__name__}: {e}"], []
    if fails:
        print(f"FAIL {spec.name}")
    else:
        remember(out, source)
        print(f"PASS {spec.name}")
    print("".join(f"  {line}\n" for line in fails + notes), end="", flush=True)
    return not fails


async def main(paths, spec):
    """Return (exit code, whether the assembly stands and wants its GIF)."""
    if not shutil.which(SERVER):
        sys.exit(f"{SERVER} not found on PATH")
    # The server logs every request to stderr; what goes wrong comes back in the answers.
    with open(os.devnull, "w") as quiet:
        async with stdio_client(StdioServerParameters(command=SERVER), errlog=quiet) as (r, w):
            async with ClientSession(r, w) as session:
                await session.initialize()
                tools = {t.name: (getattr(t, "inputSchema", None) or t.input_schema) for t in (await session.list_tools()).tools}
                loaded, bad, plan, materials = {}, 0, None, material_names()
                if materials is None:
                    print(f"NOTE material names are not checked: {SERVER}'s material_ids.json not found")
                for p in paths:
                    loaded[p], errors = load(p, tools, materials)
                    for e in errors:
                        print(f"DRY {p.name} {e}")
                    bad += bool(errors)
                if spec:
                    text = spec.read_text(encoding="utf-8")
                    plan, errors = mates.read(text)
                    errors = list(dict.fromkeys(lint_spec.lint(text)[0] + errors))
                    for e in errors:
                        print(f"DRY {spec.name} {e}")
                    bad += bool(errors)
                if bad:
                    print(f"{bad} of {len(paths) + bool(spec)} files have mistakes; nothing built")
                    return 1, False
                from assembly import held, part_files  # needs pywin32: Windows only, unlike the checks above
                from make_gif import solidworks
                try:
                    sw = solidworks()
                except Exception as e:
                    print(f"No running SolidWorks: start it, wait until it answers and run again ({e})")
                    return 1, False
                files = {p.with_suffix(".SLDPRT") for p in paths}
                if spec:
                    files |= {spec.parent / f"{plan.assembly.file}.SLDASM", *part_files(plan.assembly, spec.parent)[0].values()}
                clashes = name_clashes(sorted(files), await open_files(session))
                if clashes:
                    print("FAIL nothing built\n  " + "\n  ".join(clashes))
                    return 1, False
                with held(sw):
                    failed = await build_parts(session, paths, loaded)
                    if not spec:
                        return bool(failed), False
                    if failed:
                        print(f"{spec.name} not built: {failed} parts failed")
                        return 1, False
                    stands = await build_assembly(session, sw, spec, plan)
                return not stands, stands and plan.assembly.render is not None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    files = [Path(a).resolve() for a in sys.argv[1:]]
    if not files:
        sys.exit(__doc__)
    missing = [f for f in files if not f.is_file()]
    if missing:
        sys.exit("not found: " + ", ".join(map(str, missing)))
    specs = [f for f in files if f.name.endswith(".assembly.txt")]
    parts = [f for f in files if f not in specs]
    if len(specs) > 1 or any(p.suffix != ".py" for p in parts):
        sys.exit("takes part files (.py) and at most one assembly spec (.assembly.txt)")
    code, wants_gif = asyncio.run(main(parts, specs[0] if specs else None))
    if wants_gif:
        import make_gif
        make_gif.main([str(specs[0])])
    sys.exit(int(code))
