# /// script
# dependencies = []
# ///
"""Check a vibe-modelling build spec, delta spec or assembly spec against the format in build-spec.md. Standard library only.

Usage: uv run lint_spec.py SPEC_FILE   (or "-" to read stdin)
Prints ERROR / WARN lines; exit code 1 if any ERROR.
"""
import re
import sys
from dataclasses import dataclass

FULL_HEADERS = ("PART", "ORIENTATION", "DATUM", "PARAMETERS", "EXPECT")
DELTA_HEADERS = ("DELTA", "CHANGED", "AFFECTED", "EXPECT")
ASSEMBLY_HEADERS = ("ASSEMBLY", "COMPONENTS", "MATES", "EXPECT")
NEEDS_END_CONDITION = re.compile(r"\b(extrude|cut|hole|revolve|boss)\b", re.I)
END_CONDITION = re.compile(r"\b(blind|through|up to|offset)\b|\d+\s*°", re.I)
TWO_WAY = re.compile(r"\b(mid-?plane|both directions|two directions|symmetric(?:ally)? (?:extrude|cut))\b", re.I)
FORBIDDEN_REFERENCES = (
    (re.compile(r"\b(Face|Edge|Plane|Sketch|Vertex)\d+\b"), "index-based reference"),
    (re.compile(r"\b(Cut|Boss)-Extrude\d+\b|\b(Fillet|Chamfer|Revolve)\d+\b"), "CAD-generated feature name"),
    (re.compile(r"\b(Planta|Alzado|Vista lateral|Plano \w+)\b"), "localized plane name; use top / front / right"),
)
FEATURE = re.compile(r"^(\d+)\.\s+([^:·]+):\s*(.*)$")
PARAMETER = re.compile(r"([A-Za-z_]\w*)=(\S+)")
NAME = re.compile(r"[A-Za-z_]\w*")
MATH_NAMES = frozenset("sin cos tan asin acos atan atan2 sqrt pi radians degrees abs min max round".split())
COPIES_FEATURE = re.compile(r"\b(pattern|mirror)\b", re.I)
EXPECT_BLOCK = re.compile(r"^EXPECT:.*(?:\n[ \t].*)*", re.M)  # includes indented continuation lines
VOLUME = re.compile(r"\bvolume\b[^·\n]*\d", re.I)

# Assembly spec: COMPONENTS, DRIVER, EXPLODE, COLOURS and RENDER (build-spec.md § Render)
NUMBER = r"\d+(?:\.\d+)?"
COMPONENT = re.compile(r"^([\w-]+) = (.+?)(?: v(\d+)|, bought)$")
DRIVER = re.compile(r"^angle ([\w-]+)\.\S.* to ([\w-]+)\.\S")
EXPLODE_STEP = re.compile(r"^(\d+)\. ([\w-]+) · (.+) · (%s)(?: ?mm)?$" % NUMBER)
DIRECTION = re.compile(r"^(?:up|down|front|back|left|right|[+-][XYZ]|outward along ([\w-]+)\.(.+) axis)$")
COLOUR = re.compile(r"^([\w-]+) = #([0-9a-fA-F]{6})(?: · transparent (%s))?$" % NUMBER)
RENDER_FIELDS = (
    ("file", re.compile(r"^(\S+\.gif)$")),
    ("size", re.compile(r"^(\d+) [×x] (\d+) px$")),
    ("view", re.compile(r"^view (isometric|front|top|right)$")),
    ("turn", re.compile(r"^turn (%s)° in (\d+) frames$" % NUMBER)),
    ("explode", re.compile(r"^explode (\d+) frames per step$")),
    ("hold", re.compile(r"^hold (%s) s$" % NUMBER)),
    ("frame", re.compile(r"^(\d+) ms per frame$")),
)
CUTAWAY = re.compile(r"^cutaway ([\w-]+(?:, ?[\w-]+)*)$")
ORBIT = re.compile(r"^orbit (%s)°$" % NUMBER)
PLACED = re.compile(r"^([\w-]+) · at \(([^,()]+), ([^,()]+), ([^,()]+)\) mm(?: · rotated \(([^,()]+), ([^,()]+), ([^,()]+)\)°)?$")
SIGNED_NUMBER = re.compile(r"^[-−]?%s$" % NUMBER)


@dataclass(frozen=True)
class Feature:
    line: int
    number: int
    name: str
    body: str


def parse(text: str) -> tuple[dict[str, tuple[int, str]], list[Feature]]:
    """Return headers {KEY: (line, value)} and features; indented lines continue the previous feature."""
    headers: dict[str, tuple[int, str]] = {}
    features: list[Feature] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        feature = FEATURE.match(line)
        header = re.match(r"^([A-Z]+):\s*(.*)$", line)
        if feature:
            features.append(Feature(number, int(feature.group(1)), feature.group(2).strip(), feature.group(3)))
        elif header and not raw[0].isspace():
            headers[header.group(1)] = (number, header.group(2))
        elif features and raw[0].isspace():
            last = features.pop()
            features.append(Feature(last.line, last.number, last.name, last.body + " " + line))
    return headers, features


def lint(text: str) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    headers, features = parse(text)
    is_delta = "DELTA" in headers
    is_assembly = "ASSEMBLY" in headers
    required = DELTA_HEADERS if is_delta else ASSEMBLY_HEADERS if is_assembly else FULL_HEADERS
    errors = ["missing %s line" % key for key in required if key not in headers]
    for number, raw in enumerate(text.splitlines(), start=1):
        for pattern, reason in FORBIDDEN_REFERENCES:
            match = pattern.search(raw)
            if match:
                errors.append("line %d: %s (%s)" % (number, reason, match.group(0)))
    if is_assembly:
        return errors + read_assembly(text)[1], []
    if is_delta:
        return errors, []

    if "PART" in headers:
        line, value = headers["PART"]
        if not re.match(r"^\S+ v\d+\b", value):
            errors.append("line %d: PART has no version after the part name (motor-plate v1)" % line)
        if "units" not in value:
            errors.append("line %d: PART has no units" % line)
    errors += check_features(features)
    expect = EXPECT_BLOCK.search(text)
    if expect and not VOLUME.search(expect.group(0)):
        errors.append("line %d: EXPECT has no volume" % headers["EXPECT"][0])
    parameter_errors, warnings = check_parameters(headers, text)
    return errors + parameter_errors, warnings


def check_features(features: list[Feature]) -> list[str]:
    if not features:
        return ["no numbered features"]
    errors = []
    expected = list(range(1, len(features) + 1))
    if [f.number for f in features] != expected:
        errors.append("features are not numbered 1..%d in order" % len(features))
    names = [f.name.lower() for f in features]
    errors += ["line %d: feature name %r used twice" % (f.line, f.name) for f in features if names.count(f.name.lower()) > 1]
    for f in features:
        slots = [s for s in f.body.split("·") if s.strip()]
        if len(slots) < 2:
            errors.append("line %d: %s has fewer than 2 slots; separate what · where · how far with ' · '" % (f.line, f.name))
        what = slots[0] if slots else ""
        if TWO_WAY.search(f.body):
            errors.append("line %d: %s extrudes or cuts both ways; go one way from an offset plane" % (f.line, f.name))
        if NEEDS_END_CONDITION.search(what) and not COPIES_FEATURE.search(what) and not END_CONDITION.search(f.body):
            errors.append("line %d: %s has no end condition (blind, through all, up to, angle)" % (f.line, f.name))
    return errors


def check_parameters(headers: dict[str, tuple[int, str]], text: str) -> tuple[list[str], list[str]]:
    if "PARAMETERS" not in headers:
        return [], []
    line, value = headers["PARAMETERS"]
    parameters = dict(PARAMETER.findall(value))
    errors = [
        "line %d: %s uses undefined %s" % (line, name, used)
        for name, expression in parameters.items()
        for used in NAME.findall(expression)
        if used not in parameters and used not in MATH_NAMES
    ]
    without_definitions = PARAMETER.sub(lambda m: m.group(2), text)
    warnings = [
        "parameter %s is defined but never used" % name
        for name in parameters
        if not re.search(r"(?<!\w)(?<!\w\.)%s(?!\w)" % re.escape(name), without_definitions)
    ]
    return errors, warnings


@dataclass(frozen=True)
class Render:
    file: str
    width: int
    height: int
    view: str
    turn: float  # degrees
    turn_frames: int
    explode_frames: int  # per step
    hold: float  # seconds
    frame_ms: int
    cutaway: tuple[str, ...] = ()  # instances hidden for an extra turn
    orbit: float = 0.0  # degrees the camera turns during the explode


@dataclass(frozen=True)
class Assembly:
    file: str
    components: dict[str, tuple[str, int | None]]  # instance -> (part name, version; None if bought)
    driver: tuple[str, str] | None  # the two instances of the angle mate; None for "DRIVER: none"
    explode: tuple[tuple[int, str, str, float], ...]  # (step, instance, direction, mm)
    colours: dict[str, tuple[float, float, float, float]]  # part name -> (r, g, b, transparency), 0..1
    render: Render | None


def sections(text: str) -> dict[str, tuple[int, str, list[tuple[int, str]]]]:
    """{KEY: (line, value, [(line, indented line)])} for the unindented KEY: lines."""
    found: dict[str, tuple[int, str, list[tuple[int, str]]]] = {}
    current = None
    for number, raw in enumerate(text.splitlines(), start=1):
        header = re.match(r"^([A-Z]+):\s*(.*)$", raw)
        if header:
            current = found.setdefault(header.group(1), (number, header.group(2).strip(), []))
        elif current and raw.strip() and raw[0].isspace():
            current[2].append((number, raw.strip()))
    return found


def read_assembly(text: str) -> tuple[Assembly, list[str]]:
    """Parse the lines the renderer uses; return (assembly, errors)."""
    found = sections(text)
    errors: list[str] = []
    file = re.search(r"\bfile (\S+)", found.get("ASSEMBLY", (0, "", []))[1])
    components = {}
    for line, value in found.get("COMPONENTS", (0, "", []))[2]:
        match = COMPONENT.match(value)
        if match:
            components[match.group(1)] = (match.group(2), int(match.group(3)) if match.group(3) else None)
        else:
            errors.append("line %d: component is not '<instance> = <part> v<n>' or '<designation>, bought'" % line)
    parts = {part for part, _ in components.values()}

    driver = None
    if "DRIVER" in found and found["DRIVER"][1] != "none":
        line, value, _ = found["DRIVER"]
        match = DRIVER.match(value)
        if match:
            driver = (match.group(1), match.group(2))
            errors += ["line %d: DRIVER instance %s is not in COMPONENTS" % (line, i) for i in driver if i not in components]
        elif "RENDER" in found:
            errors.append("line %d: DRIVER is not 'angle <instance>.<reference> to <instance>.<reference>'" % line)

    explode = []
    for line, value in found.get("EXPLODE", (0, "", []))[2]:
        match = EXPLODE_STEP.match(value)
        direction = DIRECTION.match(match.group(3)) if match else None
        if not direction:
            errors.append("line %d: explode step is not '<step>. <instance> · <up | down | front | back | left | right"
                          " | +X..-Z | outward along <instance>.<feature> axis> · <mm>'" % line)
            continue
        errors += ["line %d: %s is not in COMPONENTS" % (line, i)
                   for i in (match.group(2), direction.group(1)) if i and i not in components]
        explode.append((int(match.group(1)), match.group(2), match.group(3), float(match.group(4))))

    colours = {}
    for line, value in found.get("COLOURS", (0, "", []))[2]:
        match = COLOUR.match(value)
        if not match:
            errors.append("line %d: colour is not '<part> = #rrggbb [· transparent <0..1>]'" % line)
            continue
        part, hex_rgb, transparency = match.group(1), match.group(2), float(match.group(3) or 0)
        if part not in parts:
            errors.append("line %d: COLOURS part %s is not a part in COMPONENTS" % (line, part))
        if part in colours:
            errors.append("line %d: %s coloured twice" % (line, part))
        if transparency > 1:
            errors.append("line %d: transparent %s is outside 0..1" % (line, match.group(3)))
        colours[part] = tuple(int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (transparency,)

    errors += read_placed(found, components)
    render, render_errors = read_render(found, explode, driver, components)
    errors += render_errors
    if "COLOURS" in found:
        errors += ["line %d: part %s has no COLOURS line" % (found["COLOURS"][0], part)
                   for part in sorted(parts - set(colours))]
    assembly = Assembly(file.group(1) if file else "", components, driver, tuple(explode), colours, render)
    return assembly, errors


def read_placed(found, components) -> list[str]:
    """PLACED: static parts inserted fixed at a computed transform; they carry no mates."""
    mated = {i for _, v in found.get("MATES", (0, "", []))[2] for i in re.findall(r"(?:^|\s)([\w-]+)\.", v)}
    errors = []
    for line, value in found.get("PLACED", (0, "", []))[2]:
        match = PLACED.match(value)
        if not match or not all(SIGNED_NUMBER.match(n) for n in match.groups()[1:] if n):
            errors.append("line %d: placement is not '<instance> · at (<x>, <y>, <z>) mm [· rotated (<rx>, <ry>, <rz>)°]'" % line)
        elif match.group(1) not in components:
            errors.append("line %d: %s is not in COMPONENTS" % (line, match.group(1)))
        elif match.group(1) in mated:
            errors.append("line %d: %s is placed fixed and also has mates" % (line, match.group(1)))
    return errors


def read_render(found, explode, driver, components) -> tuple[Render | None, list[str]]:
    if "RENDER" not in found:
        return None, ["line %d: COLOURS without RENDER" % found["COLOURS"][0]] if "COLOURS" in found else []
    line, value, _ = found["RENDER"]
    fields = [f.strip() for f in value.split("·")]
    cutaway, orbit = (), 0.0
    if len(fields) > len(RENDER_FIELDS) and fields[len(RENDER_FIELDS)].startswith("cutaway"):
        match = CUTAWAY.match(fields.pop(len(RENDER_FIELDS)))
        cutaway = tuple(re.split(r", ?", match.group(1))) if match else ("?",)
    if len(fields) > len(RENDER_FIELDS) and fields[len(RENDER_FIELDS)].startswith("orbit"):
        match = ORBIT.match(fields.pop(len(RENDER_FIELDS)))
        orbit = float(match.group(1)) if match else -1.0
    if cutaway == ("?",) or orbit < 0 or len(fields) != len(RENDER_FIELDS):
        return None, ["line %d: RENDER needs %d fields: <file>.gif · <w> × <h> px · view <v> · turn <deg>° in <n> frames"
                      " · explode <n> frames per step · hold <s> s · <ms> ms per frame [· cutaway <instance>, ...] [· orbit <deg>°]"
                      % (line, len(RENDER_FIELDS))]
    values = []
    errors = []
    for (name, pattern), field in zip(RENDER_FIELDS, fields):
        match = pattern.match(field)
        if match:
            values += match.groups()
        else:
            errors.append("line %d: RENDER field %r is not '%s'" % (line, field, pattern.pattern.strip("^$")))
    if errors:
        return None, errors
    render = Render(values[0], int(values[1]), int(values[2]), values[3], float(values[4]), int(values[5]),
                    int(values[6]), float(values[7]), int(values[8]), cutaway, orbit)
    errors += ["line %d: cutaway instance %s is not in COMPONENTS" % (line, i) for i in cutaway if i not in components]
    if "COLOURS" not in found:
        errors.append("line %d: RENDER without COLOURS" % line)
    if "DRIVER" not in found:
        errors.append("line %d: RENDER without a DRIVER line" % line)
    if (render.turn == 0) != (render.turn_frames == 0):
        errors.append("line %d: turn and its frames must both be 0 or both be more" % line)
    if "DRIVER" in found and driver is None and render.turn:
        errors.append("line %d: RENDER turns, but there is no DRIVER" % line)
    if explode and not render.explode_frames:
        errors.append("line %d: EXPLODE has steps, but explode has 0 frames per step" % line)
    if not (render.width and render.height and render.frame_ms):
        errors.append("line %d: size and ms per frame must be more than 0" % line)
    return render, errors


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    text = sys.stdin.read() if argv[0] == "-" else open(argv[0], encoding="utf-8").read()
    errors, warnings = lint(text)
    for message in errors:
        print("ERROR " + message)
    for message in warnings:
        print("WARN " + message)
    print("%d error(s), %d warning(s)" % (len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
