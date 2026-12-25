"""Read the build side of an assembly spec (poses, mates, MOVES, DRIVER, EXPECT) and match each mate to faces.

Standard library only, no SolidWorks: assembly.py feeds it the faces it reads and makes the mates it picks.
Lengths in mm. A pose is (rotation rows, shift): p_assembly = rotation · p_part + shift.
"""
import math
import re
from dataclasses import dataclass, replace

import lint_spec

TOL = 0.01  # mm: how well a mate must hold at the poses, and how far a part may leave its pose
ROLE_PLANES = {"front": (0, 0, 1), "top": (0, 1, 0), "right": (1, 0, 0)}
DIRECTIONS = {"front": (0, 0, 1), "back": (0, 0, -1), "rear": (0, 0, -1), "top": (0, 1, 0),
              "above": (0, 1, 0), "bottom": (0, -1, 0), "below": (0, -1, 0),
              "right": (1, 0, 0), "left": (-1, 0, 0), "+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0),
              "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
NUMBER = r"[-−]?\d+(?:\.\d+)?"
MATE = re.compile(r"^([\w-]+)\.(.+?) (concentric|coincident|parallel|distance (%s)(?: ?mm)?) ([\w-]+)\.(.+)$" % lint_spec.NUMBER)
DRIVER = re.compile(r"^angle ([\w-]+)\.(.+?) to ([\w-]+)\.(.+)$")
SENSE = re.compile(r"positive = (counter-?|anti-?)?clockwise,? seen from (?:the )?([\w+−-]+)")
ORIGIN = re.compile(r"^([\w-]+) origin at (\(.*\))$")
POINT = re.compile(r"\((%s), ?(%s), ?(%s)\)" % (NUMBER, NUMBER, NUMBER))


@dataclass(frozen=True)
class Ref:
    instance: str
    text: str
    kind: str  # "axis", "plane" (role plane) or "face"
    name: str = ""  # the role of a plane, the named feature of an axis; a face is resolved against its part


@dataclass(frozen=True)
class Mate:
    label: str  # "line 12: a.x concentric b.y"
    relation: str  # concentric, coincident, distance, parallel or angle
    a: Ref
    b: Ref
    distance: float = 0.0
    aligned: bool | None = None  # what the qualifier asks; None: the poses decide


@dataclass(frozen=True)
class Plan:
    assembly: lint_spec.Assembly
    mates: tuple[Mate, ...]
    driver: Mate | None
    sense: tuple | None  # the axis a positive DRIVER angle turns about, by the right-hand rule
    angles: tuple[float, ...]
    origins: dict  # instance -> (a position per angle, tolerance in mm)
    unchecked: tuple[str, ...]  # EXPECT items this script cannot measure
    moves: tuple[str, ...]  # the instances inserted free, in COMPONENTS order; the others are fixed at their poses


@dataclass(frozen=True)
class Surface:
    """A cylinder's axis, a flat face or a role plane, in one coordinate system."""
    kind: str  # "axis" or "plane"
    point: tuple  # on the axis at mid-face, or on the plane
    direction: tuple  # unit: along the axis, or the outward normal
    half: float  # half the length of the axis, or the reach of the face
    features: tuple = ()  # names of the features it belongs to
    radius: float = 0.0
    key: tuple = ()  # the face's box in its part (approximate)


# --- Reading ------------------------------------------------------------------------------------------

def read_ref(instance, text, relation):
    text = text.strip()
    role = re.match(r"^(front|top|right) plane$", text)
    if role:
        return Ref(instance, text, "plane", role.group(1))
    if relation == "concentric" or re.search(r"(^|\s)axis$", text):
        return Ref(instance, text, "axis", re.sub(r"(^|\s)axis$", "", text).strip())
    return Ref(instance, text, "face") if re.search(r"\bface\b", text) else None


def read(text):
    """(Plan, errors) of an assembly spec."""
    assembly, _ = lint_spec.read_assembly(text)
    found = lint_spec.sections(text)
    errors, mates, driver, sense = [], [], None, None

    def refs(line, relation, first, second):
        pair = [read_ref(*first, relation), read_ref(*second, relation)]
        for ref, (instance, said) in zip(pair, (first, second)):
            if ref is None:
                errors.append(f"line {line}: '{said}' is not an axis, a role plane (front / top / right plane) or a face")
            if instance not in assembly.components:
                errors.append(f"line {line}: {instance} is not in COMPONENTS")
        if first[0] == second[0]:
            errors.append(f"line {line}: both sides are {first[0]}")
        return pair

    for line, value in found.get("MATES", (0, "", []))[2]:
        body, *qualifiers = (part.strip() for part in value.split("·"))
        match = MATE.match(body)
        if not match:
            errors.append(f"line {line}: mate is not '<instance>.<reference> <concentric | coincident | distance <n>"
                          " | parallel> <instance>.<reference>'")
            continue
        one, ref_a, said, mm, two, ref_b = match.groups()
        relation = said.split()[0]
        a, b = refs(line, relation, (one, ref_a), (two, ref_b))
        aligned = True if "aligned" in qualifiers else False if "anti-aligned" in qualifiers else None
        if a and b:
            if relation == "concentric" and {a.kind, b.kind} != {"axis"}:
                errors.append(f"line {line}: concentric takes two axes")
            mates.append(Mate(f"line {line}: {body}", relation, a, b, float(mm or 0), aligned))

    line, value, _ = found.get("DRIVER", (0, "none", []))
    if value != "none":
        body = value.split("·")[0].strip()
        match = DRIVER.match(body)
        a, b = refs(line, "angle", match.groups()[:2], match.groups()[2:]) if match else (None, None)
        if a and b and "axis" not in (a.kind, b.kind):
            driver = Mate(f"line {line}: DRIVER {body}", "angle", a, b)
        else:
            errors.append(f"line {line}: DRIVER is not 'angle <instance>.<role plane or face> to <instance>.<role plane or face>'")
        turn = SENSE.search(value)
        axis = DIRECTIONS.get(turn.group(2).replace("−", "-")) if turn else None
        if axis:
            sense = axis if turn.group(1) else tuple(-v for v in axis)

    moves, moves_errors = read_moves(found, assembly, mates, driver)
    angles, origins, unchecked, expect_errors = read_expect(found, assembly, len(mates) + bool(driver), driver)
    return Plan(assembly, tuple(mates), driver, sense, angles, origins, unchecked, moves), errors + moves_errors + expect_errors


def read_moves(found, assembly, mates, driver):
    """(the instances that are inserted free, errors); every other instance is fixed at its pose."""
    if "MOVES" not in found:
        return (), ["missing MOVES line: 'MOVES: <instance>, <instance>, ...' lists the instances that move, the others are"
                    " fixed; 'MOVES: none' for a static assembly"]
    line, value, more = found["MOVES"]
    names = [n.strip() for n in " ".join([value, *(v for _, v in more)]).split(",")]
    if names == ["none"]:
        turns = [f"{driver.label}: nothing can turn with MOVES: none"] if driver else []
        return (), both_fixed(assembly, mates, ()) + turns
    unknown = [f"line {line}: MOVES: {n or 'an empty name'} is not in COMPONENTS" for n in names if n not in assembly.components]
    moves = tuple(i for i in assembly.components if i in names)
    mated = {r.instance for x in mates for r in (x.a, x.b)}
    errors = [f"line {line}: MOVES: {i} is the ground part, which is fixed" for i in moves if i == assembly.ground]
    errors += [f"line {line}: MOVES: {i} has no line under MATES: mate it, or leave it out and it is fixed at its pose"
               for i in moves if i not in mated and i != assembly.ground]
    # with a misspelt name the part it means would count as fixed
    return moves, unknown or errors + both_fixed(assembly, (*mates, *([driver] if driver else [])), moves)


def both_fixed(assembly, mates, moves):
    return [f"{x.label}: {x.a.instance} and {x.b.instance} are both fixed, neither is in MOVES: leave the mate out, or list"
            " the one that moves" for x in mates
            if all(r.instance in assembly.components and r.instance not in moves for r in (x.a, x.b))]


def mate_order(mates):
    """Indices of mates in the order to make them: plane and face mates first, then axis mates, each in spec order.
    A concentric mate made first may turn a part over about the axis; a plane mate holds it in its pose."""
    return sorted(range(len(mates)), key=lambda k: "axis" in (mates[k].a.kind, mates[k].b.kind))


def read_expect(found, assembly, mate_count, driver):
    line, value, more = found.get("EXPECT", (0, "", []))
    items = [i.strip() for i in " ".join([value] + [v for _, v in more]).split("·") if i.strip()]
    errors, angles, origins, unchecked = [], (0.0,), {}, []
    listed = re.search(r"DRIVER ([^°]+)°", value)
    if driver:
        try:
            angles = tuple(lint_spec.number(a) for a in listed.group(1).split("/"))
        except (AttributeError, ValueError):
            errors.append(f"line {line}: EXPECT gives no DRIVER angles ('no interference at DRIVER 0/90/180/270°')")
    for item in items:
        count = re.match(r"^(\d+) (components|mates)$", item)
        origin = ORIGIN.match(item)
        if count:
            have = len(assembly.components) if count.group(2) == "components" else mate_count
            if have != int(count.group(1)):
                errors.append(f"line {line}: EXPECT {item}, the spec lists {have}"
                              + (" (DRIVER included)" if count.group(2) == "mates" and driver else ""))
        elif origin:
            name, points = origin.group(1), POINT.findall(origin.group(2))
            if name not in assembly.components:
                errors.append(f"line {line}: {name} is not in COMPONENTS")
            elif len(points) != len(angles) or len(points) != origin.group(2).count("("):
                errors.append(f"line {line}: {name} origin has {len(points)} readable positions for {len(angles)} angles")
            else:
                decimals = max(len(n.partition(".")[2]) for p in points for n in p)
                origins[name] = (tuple(tuple(lint_spec.number(n) for n in p) for p in points), max(TOL, 0.5 * 10 ** -decimals))
        elif not item.startswith("no interference"):
            unchecked.append(item)
    return angles, origins, tuple(unchecked), errors


# --- Geometry -----------------------------------------------------------------------------------------

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def along(point, direction, mm):
    return tuple(p + mm * d for p, d in zip(point, direction))


def pose(x, y, z, rx, ry, rz):
    """Rotations about the assembly axes, X then Y then Z: R = Rz · Ry · Rx."""
    (ca, sa), (cb, sb), (cc, sc) = ((math.cos(math.radians(d)), math.sin(math.radians(d))) for d in (rx, ry, rz))
    return ((cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa),
            (sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa),
            (-sb, cb * sa, cb * ca)), (x, y, z)


def turned(rotation, vector):
    return tuple(dot(row, vector) for row in rotation)


def placed(surface, at):
    rotation, shift = at
    return replace(surface, point=along(turned(rotation, surface.point), shift, 1), direction=turned(rotation, surface.direction))


def drift(was, now, reach):
    """How far a part of this reach left a pose, in mm."""
    turn = max(math.dist([row[i] for row in was[0]], [row[i] for row in now[0]]) for i in range(3))
    return math.dist(was[1], now[1]) + turn * reach


def turn_axis(before, after):
    """The axis the rotation from before to after turns about (right-hand rule), scaled by sin(angle)."""
    turn = [[dot(after[i], before[j]) for j in range(3)] for i in range(3)]  # after · beforeᵀ
    return tuple((turn[j][i] - turn[i][j]) / 2 for i, j in ((1, 2), (2, 0), (0, 1)))


def ends(axis):
    return [along(axis.point, axis.direction, s * axis.half) for s in (-1, 1)]


def off_line(point, axis):
    return math.hypot(*cross([p - q for p, q in zip(point, axis.point)], axis.direction))


def off_plane(point, plane):
    return abs(dot([p - q for p, q in zip(point, plane.point)], plane.direction))


def miss(relation, distance, a, b):
    """How far the relation is from holding, in mm over the length of the faces."""
    if a.kind != b.kind:
        axis, plane = (a, b) if a.kind == "axis" else (b, a)
        if relation == "parallel":
            return abs(dot(axis.direction, plane.direction)) * 2 * axis.half
        return max(abs(off_plane(p, plane) - distance) for p in ends(axis))
    tilt = math.hypot(*cross(a.direction, b.direction)) * max(a.half, b.half)
    if relation in ("parallel", "angle"):
        return tilt
    if a.kind == "axis":
        return max(abs(off_line(p, line) - distance) for line, other in ((a, b), (b, a)) for p in ends(other))
    return abs(off_plane(b.point, a) - distance) + tilt


def same(relation, a, b):
    """Two surfaces that say the same in this relation: one line, one plane, or for parallel one direction."""
    if a.kind == "plane" and dot(a.direction, b.direction) < 0 and relation != "parallel":
        return False
    return miss("parallel" if relation == "parallel" else "coincident", 0, a, b) <= TOL


# --- Matching -----------------------------------------------------------------------------------------

def candidates(ref, surfaces, reach):
    """The surfaces of a part (in its own coordinates) that a reference can mean. LookupError: none."""
    if ref.kind == "plane":
        return [Surface("plane", (0, 0, 0), ROLE_PLANES[ref.name], reach, (ref.text,))]
    if ref.kind == "axis":
        found = [s for s in surfaces if s.kind == "axis"]
        if not found:
            raise LookupError(f"{ref.instance} has no cylindrical face")
        return found
    names = sorted({f for s in surfaces for f in s.features}, key=len, reverse=True)
    of = re.search(r"\bface of (.+)$", ref.text)
    name = next((n for n in names if n.lower() == of.group(1).lower()
                 or of.group(1).lower().startswith(n.lower() + " ")), None) if of else \
        next((n for n in names if ref.text.lower().startswith(n.lower() + " ")), None)
    if name is None:
        raise LookupError(f"{ref.instance}: '{ref.text}' names no feature with a face (there are: {', '.join(sorted(names))})")
    words = (ref.text[:of.start()] if of else ref.text[len(name):]).lower().split()
    found = [s for s in surfaces if s.kind == "plane" and name in s.features]
    for word in words:
        if word in DIRECTIONS:
            found = [s for s in found if dot(s.direction, DIRECTIONS[word]) > 0.7]
    if not found:
        raise LookupError(f"{ref.instance}: {name} has no flat '{' '.join(words)}'")
    return found


def named(ref, surface):
    return ref.kind != "axis" or ref.name.lower() in (f.lower() for f in surface.features)


def pick(mate, first, second):
    """The pair of surfaces (in assembly coordinates, at the poses) a mate means.
    Returns (a, b, note). LookupError: it does not hold at the poses, or the names leave more than one reading."""
    pairs = [(miss(mate.relation, mate.distance, a, b), a, b) for a in first for b in second]
    rank = lambda p: named(mate.a, p[1]) + named(mate.b, p[2])
    holding = [p for p in pairs if p[0] <= TOL]
    if not holding:
        best = max(map(rank, pairs))
        off, a, b = min((p for p in pairs if rank(p) == best), key=lambda p: p[0])
        raise LookupError(f"off by {off:.3f} mm at the poses ({describe(a)} to {describe(b)})")

    def readings(some):
        kinds = []
        for p in some:
            if not any(same(mate.relation, p[1], k[1]) and same(mate.relation, p[2], k[2]) for k in kinds):
                kinds.append(p)
        return kinds

    left = holding
    if len(readings(left)) > 1:  # only now the name counts
        best = max(map(rank, left))
        left = [p for p in left if rank(p) == best]
    if len(readings(left)) > 1:
        raise LookupError("more than one pair holds and the names do not settle it: "
                          + "; ".join(f"{describe(a)} to {describe(b)}" for _, a, b in readings(left)))
    _, a, b = min(left, key=lambda p: (-rank(p), abs(p[1].radius - p[2].radius), -p[1].half - p[2].half))
    if mate.aligned is not None and a.kind == b.kind == "plane" and (dot(a.direction, b.direction) > 0) != mate.aligned:
        raise LookupError(f"the normals are {'opposed' if mate.aligned else 'aligned'} at the poses")
    other = [f"{ref.instance}.{ref.name} is on another axis; mated {describe(got)}"
             for ref, got, options in ((mate.a, a, first), (mate.b, b, second))
             if ref.kind == "axis" and not named(ref, got) and any(named(ref, s) for s in options)
             and not any(named(ref, s) and same("coincident", s, got) for s in options)]
    return a, b, "; ".join(other)


def describe(surface):
    at = "(%s)" % ", ".join(f"{v:.3f}" for v in surface.point)
    return f"{' / '.join(surface.features) or 'unnamed'} {surface.kind} at {at}"
