"""Read an assembly spec and check its lines against the format in solidworks.md; build.py and make_gif.py use it. Standard library only."""
import re
from dataclasses import dataclass, field

ASSEMBLY_HEADERS = ("ASSEMBLY", "COMPONENTS", "MATES", "EXPECT")
FORBIDDEN_REFERENCES = (
    (re.compile(r"\b(Face|Edge|Plane|Sketch|Vertex)\d+\b"), "index-based reference"),
    (re.compile(r"\b(Cut|Boss)-Extrude\d+\b|\b(Fillet|Chamfer|Revolve)\d+\b"), "CAD-generated feature name"),
    (re.compile(r"\b(Planta|Alzado|Vista lateral|Plano \w+)\b"), "localized plane name; use top / front / right"),
)
NUMBER = r"\d+(?:\.\d+)?"
COMPONENT = re.compile(r"^([\w-]+) = (.+?)(?: v(\d+)|, bought)$")
DRIVER = re.compile(r"^angle ([\w-]+)\.\S.* to ([\w-]+)\.\S")
EXPLODE_STEP = re.compile(r"^(\d+)\. ([\w-]+) · (.+) · (%s)(?: ?mm)?$" % NUMBER)
DIRECTION = re.compile(r"^(?:up|down|front|back|left|right|[+-][XYZ]|outward along ([\w-]+)\.(.+) axis)$")
COLOUR = re.compile(r"^([\w-]+) = #([0-9a-fA-F]{6})(?: · (see-through))?$")
OLD_COLOUR = re.compile(r"· transparent\b")
VIEWS = {"isometric": (1, 1, 1), "front": (0, 0, 1), "top": (0, 1, 0), "right": (1, 0, 0)}  # where the camera looks from
VIEW_DIRECTION = r"(isometric|front|top|right|\([^()]+\))"
VIEW = re.compile(r"^view (?:from )?%s(?: to %s)?$" % (VIEW_DIRECTION, VIEW_DIRECTION))
TURN = re.compile(r"^turn (%s)°(?: in \d+ frames)?$" % NUMBER)
OLD_RENDER_FIELD = re.compile(  # in older specs; the renderer decides these now
    r"^(?:\d+ [×x] \d+ px|section [-−]?{n} mm|explode \d+ frames per step|hold {n} s|\d+ ms per frame)$".format(n=NUMBER))
PLACED = re.compile(r"^([\w-]+) · at \(([^,()]+), ([^,()]+), ([^,()]+)\) mm(?: · rotated \(([^,()]+), ([^,()]+), ([^,()]+)\)°)?$")
SIGNED_NUMBER = re.compile(r"^[-−]?%s$" % NUMBER)


def lint(text: str) -> list[str]:
    """The errors of an assembly spec."""
    assembly, assembly_errors = read_assembly(text)
    errors = ["missing %s line" % key for key in ASSEMBLY_HEADERS if key not in sections(text)]
    for number, raw in enumerate(text.splitlines(), start=1):
        for pattern, reason in FORBIDDEN_REFERENCES:
            match = pattern.search(raw)
            if match:
                errors.append("line %d: %s (%s)" % (number, reason, match.group(0)))
    return errors + assembly_errors + check_poses(assembly)


@dataclass(frozen=True)
class Render:
    file: str
    view: tuple[float, ...] = VIEWS["isometric"]  # the direction the camera looks from, in model axes
    view_to: tuple[float, ...] | None = None  # where it moves to over the explode
    turn: float = 360  # degrees


@dataclass(frozen=True)
class Assembly:
    file: str
    components: dict[str, tuple[str, int | None]]  # instance -> (part name, version; None if bought)
    driver: tuple[str, str] | None  # the two instances of the angle mate; None for "DRIVER: none"
    explode: tuple[tuple[int, str, str, float], ...]  # (step, instance, direction, mm)
    colours: dict[str, tuple[float, float, float, float]]  # part name -> (r, g, b, 1 if see-through else 0), 0..1
    render: Render | None
    ground: str = ""
    placed: dict[str, tuple[float, ...]] = field(default_factory=dict)  # instance -> (x, y, z, rx, ry, rz)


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
            errors.append("line %d: 'transparent <n>' is now 'see-through', without a number" % line if OLD_COLOUR.search(value)
                          else "line %d: colour is not '<part> = #rrggbb [· see-through]'" % line)
            continue
        part, hex_rgb, see_through = match.groups()
        if part not in parts:
            errors.append("line %d: COLOURS part %s is not a part in COMPONENTS" % (line, part))
        if part in colours:
            errors.append("line %d: %s coloured twice" % (line, part))
        colours[part] = tuple(int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (float(bool(see_through)),)

    ground = re.search(r"\bground ([\w-]+)", found.get("ASSEMBLY", (0, "", []))[1])
    placed, placed_errors = read_placed(found, components)
    errors += placed_errors
    render, render_errors = read_render(found)
    errors += render_errors
    if "COLOURS" in found:
        errors += ["line %d: part %s has no COLOURS line" % (found["COLOURS"][0], part)
                   for part in sorted(parts - set(colours))]
    assembly = Assembly(file.group(1) if file else "", components, driver, tuple(explode), colours, render,
                        ground.group(1) if ground else "", placed)
    return assembly, errors


def read_placed(found, components) -> tuple[dict[str, tuple[float, ...]], list[str]]:
    """PLACED: the pose of every instance but the ground part, at DRIVER 0°. Without mates it is fixed there."""
    placed, errors = {}, []
    for line, value in found.get("PLACED", (0, "", []))[2]:
        match = PLACED.match(value)
        if not match or not all(SIGNED_NUMBER.match(n) for n in match.groups()[1:] if n):
            errors.append("line %d: placement is not '<instance> · at (<x>, <y>, <z>) mm [· rotated (<rx>, <ry>, <rz>)°]'" % line)
        elif match.group(1) not in components:
            errors.append("line %d: %s is not in COMPONENTS" % (line, match.group(1)))
        elif match.group(1) in placed:
            errors.append("line %d: %s placed twice" % (line, match.group(1)))
        else:
            placed[match.group(1)] = tuple(number(n or "0") for n in match.groups()[1:])
    return placed, errors


def number(text: str) -> float:
    return float(text.strip().replace("−", "-"))


def check_poses(assembly: Assembly) -> list[str]:
    """Only when linting: make_gif.py still renders older specs, which gave the static parts alone a pose."""
    if assembly.ground not in assembly.components:
        return ["ASSEMBLY: ground is not an instance in COMPONENTS"]
    errors = ["%s has no PLACED line (its pose at DRIVER 0°)" % i for i in assembly.components
              if i != assembly.ground and i not in assembly.placed]
    if assembly.ground in assembly.placed:
        errors.append("%s is the ground part, at the assembly origin: no PLACED line" % assembly.ground)
    return errors


def view_direction(text: str) -> tuple[float, ...] | None:
    """A named view or (x, y, z); None when it is neither."""
    if text in VIEWS:
        return VIEWS[text]
    values = [v.strip() for v in text.strip("()").split(",")]
    if len(values) != 3 or not all(SIGNED_NUMBER.match(v) for v in values) or not any(map(number, values)):
        return None
    return tuple(map(number, values))


def read_render(found) -> tuple[Render | None, list[str]]:
    if "RENDER" not in found:
        return None, ["line %d: COLOURS without RENDER" % found["COLOURS"][0]] if "COLOURS" in found else []
    line, value, _ = found["RENDER"]
    file, *fields = [f.strip() for f in value.split("·")]
    errors = [] if re.match(r"^\S+\.gif$", file) else ["line %d: RENDER starts with %r, not <file>.gif" % (line, file)]
    settings = {}
    for text in fields:
        view, turn = VIEW.match(text), TURN.match(text)
        directions = [view_direction(d) for d in view.groups() if d] if view else [None]
        if turn:
            settings["turn"] = min(float(turn.group(1)), 360)
        elif None not in directions:
            settings.update(zip(("view", "view_to"), directions))
        elif not OLD_RENDER_FIELD.match(text):
            errors.append("line %d: RENDER field %r is not 'view <isometric | front | top | right | from (x, y, z)>"
                          " [to (x, y, z)]' or 'turn <degrees>°'" % (line, text))
    if "COLOURS" not in found:
        errors.append("line %d: RENDER without COLOURS" % line)
    return None if errors else Render(file, **settings), errors
