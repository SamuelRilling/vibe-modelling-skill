# /// script
# dependencies = []
# ///
"""Deterministic checks and EXPECT values for vibe-modelling build specs. Standard library only; all values in mm.

Commands (run with -h for details):
  boltcircle  hole spacing and coordinates on a bolt circle
  edge        hole-center-to-edge distance against the process minimum
  wall        wall left between two diameters against the process minimum
  plate       bbox and volume of a plate with rounded corners and (stepped) holes
  revolve     bbox and volume of a turned part from its half-profile polygon
  profile     bbox and volume of one outline of lines and arcs, extruded, with round holes; --tangent prints outer tangent points

Exit code 1 means a check failed; the output says which.
"""
import argparse
import math
import sys
from collections.abc import Iterable

MIN_WALL = {"machined": 1.0, "fdm": 1.2, "molded": 1.0}
MIN_EDGE_RATIO = {"machined": 1.0, "fdm": 1.0, "molded": 1.0}  # center-to-edge / hole Ø
BOLTED_EDGE_RATIO = 1.5


Point = tuple[float, float]
Bbox = tuple[float, float, float]


def bolt_circle(bcd: float, n: int, hole_d: float, start_deg: float = 0.0) -> tuple[float, list[Point]]:
    """Return (gap between neighbouring holes, list of (x, y) centers)."""
    gap = bcd * math.sin(math.pi / n) - hole_d
    centers = [
        (bcd / 2 * math.cos(math.radians(start_deg + 360 * i / n)), bcd / 2 * math.sin(math.radians(start_deg + 360 * i / n)))
        for i in range(n)
    ]
    return gap, centers


def edge_ok(
    hole_d: float, center_dist: float, process: str, bolted: bool = False, thickness: float | None = None
) -> tuple[bool, str]:
    """Return (ok, message) for a hole near an edge."""
    if process == "sheet":
        if thickness is None:
            raise ValueError("sheet metal needs --thickness")
        clear = center_dist - hole_d / 2
        ok = clear >= 2 * thickness and hole_d >= thickness
        return ok, "hole edge to part edge %.2f (min %.2f), hole Ø %.2f (min %.2f)" % (clear, 2 * thickness, hole_d, thickness)
    ratio = center_dist / hole_d
    minimum = BOLTED_EDGE_RATIO if bolted else MIN_EDGE_RATIO[process]
    return ratio >= minimum, "center to edge = %.2f × Ø (min %.2f × Ø)" % (ratio, minimum)


def wall(outer_d: float, inner_d: float) -> float:
    return (outer_d - inner_d) / 2


def parse_hole(spec: str) -> tuple[int, list[tuple[float, float | None]]]:
    """'[Nx]D[:depth][,D:depth...]' -> (count, [(d, depth or None)]). Depths from the top face; no depth = through."""
    count = 1
    if "x" in spec:
        count_text, spec = spec.split("x", 1)
        count = int(count_text)
    steps = []
    for part in spec.split(","):
        d, _, depth = part.partition(":")
        steps.append((float(d), float(depth) if depth else None))
    return count, steps


def hole_volume(steps: list[tuple[float, float | None]], thickness: float) -> float:
    """Volume removed by one stepped hole: the largest diameter present at each depth band."""
    depths = sorted({thickness} | {min(depth, thickness) for _, depth in steps if depth is not None})
    removed, top = 0.0, 0.0
    for bottom in depths:
        widest = max(d for d, depth in steps if depth is None or depth >= bottom)
        removed += math.pi * widest ** 2 / 4 * (bottom - top)
        top = bottom
    return removed


def plate(
    length: float, width: float, thickness: float, corner_r: float = 0.0, holes: Iterable[str] = ()
) -> tuple[Bbox, float]:
    """Return (bbox, volume). holes: iterable of parse_hole specs."""
    volume = length * width * thickness - 4 * (corner_r ** 2 - math.pi * corner_r ** 2 / 4) * thickness
    for spec in holes:
        count, steps = parse_hole(spec)
        volume -= count * hole_volume(steps, thickness)
    return (length, width, thickness), volume


def parse_profile(text: str) -> list[Point]:
    """'r,y r,y ...' -> [(r, y)]."""
    points = []
    for point in text.split():
        r, y = point.split(",")
        points.append((float(r), float(y)))
    return points


def revolve(points: list[Point]) -> tuple[Bbox, float]:
    """Return (bbox, volume) of a half-profile polygon (r >= 0) revolved about the vertical axis."""
    if any(r < 0 for r, _ in points):
        raise ValueError("profile radii must be >= 0")
    volume = 0.0
    for (r1, y1), (r2, y2) in zip(points, points[1:] + points[:1]):
        volume += math.pi * (y2 - y1) * (r1 * r1 + r1 * r2 + r2 * r2) / 3
    diameter = 2 * max(r for r, _ in points)
    height = max(y for _, y in points) - min(y for _, y in points)
    return (diameter, height, diameter), abs(volume)


def tangent_points(c1: Point, r1: float, c2: Point, r2: float) -> list[tuple[Point, Point]]:
    """Outer tangent lines of two circles: [(point on circle 1, point on circle 2)] for the left and right side."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dist = math.hypot(dx, dy)
    if dist <= abs(r1 - r2):
        raise ValueError("one circle lies inside the other: no outer tangent")
    base, offset = math.atan2(dy, dx), math.acos((r1 - r2) / dist)
    lines = []
    for angle in (base + offset, base - offset):
        u = (math.cos(angle), math.sin(angle))
        lines.append(((c1[0] + r1 * u[0], c1[1] + r1 * u[1]), (c2[0] + r2 * u[0], c2[1] + r2 * u[1])))
    return lines


def parse_outline(text: str) -> list[tuple]:
    """'x,y; L x,y; A x,y c cx,cy ccw|cw; ...' -> [('L', p0, p1) | ('A', p0, p1, center, sign)], closed back to the start."""
    start = cursor = tuple(map(float, text.split(";")[0].split(",")))
    segments = []
    for part in text.split(";")[1:]:
        words = part.split()
        end = tuple(map(float, words[1].split(",")))
        if words[0] == "L":
            segments.append(("L", cursor, end))
        elif words[0] == "A" and len(words) == 5 and words[2] == "c" and words[4] in ("ccw", "cw"):
            segments.append(("A", cursor, end, tuple(map(float, words[3].split(","))), 1 if words[4] == "ccw" else -1))
        else:
            raise ValueError("segment is not 'L x,y' or 'A x,y c cx,cy ccw|cw': %r" % part)
        cursor = end
    if cursor != start:
        segments.append(("L", cursor, start))
    return segments


def arc_sweep(p0: Point, p1: Point, center: Point, sign: int) -> tuple[float, float, float]:
    """(start angle, signed sweep, radius) of an arc; a coincident start and end is a full circle."""
    a0 = math.atan2(p0[1] - center[1], p0[0] - center[0])
    a1 = math.atan2(p1[1] - center[1], p1[0] - center[0])
    sweep = (a1 - a0) * sign % (2 * math.pi) or 2 * math.pi
    return a0, sign * sweep, math.hypot(p0[0] - center[0], p0[1] - center[1])


def outline_area_bbox(segments: list[tuple]) -> tuple[float, tuple[float, float, float, float]]:
    """(area, (xmin, xmax, ymin, ymax)) of a closed outline of lines and arcs (Green's theorem)."""
    area, xs, ys = 0.0, [], []
    for seg in segments:
        p0, p1 = seg[1], seg[2]
        xs.append(p0[0]); ys.append(p0[1])
        if seg[0] == "L":
            area += (p0[0] * p1[1] - p1[0] * p0[1]) / 2
            continue
        (cx, cy), (a0, sweep, r) = seg[3], arc_sweep(p0, p1, seg[3], seg[4])
        a1 = a0 + sweep
        area += (r * r * sweep + cx * r * (math.sin(a1) - math.sin(a0)) - cy * r * (math.cos(a1) - math.cos(a0))) / 2
        for k in range(-8, 9):  # axis extremes the arc passes through
            a = k * math.pi / 2
            if min(a0, a1) < a < max(a0, a1):
                xs.append(cx + r * math.cos(a)); ys.append(cy + r * math.sin(a))
    return abs(area), (min(xs), max(xs), min(ys), max(ys))


def profile(outline: str, thickness: float, holes: Iterable[tuple[float, float, float]] = (), chamfer: float = 0.0) -> tuple[Bbox, float]:
    """(bbox, volume) of the outline extruded by thickness, minus round holes (x, y, d), less a chamfer on both ends of each hole."""
    area, (x0, x1, y0, y1) = outline_area_bbox(parse_outline(outline))
    volume = area * thickness
    for _, _, d in holes:
        volume -= math.pi * d * d / 4 * thickness
        volume -= 2 * 2 * math.pi * (d / 2 + chamfer / 3) * chamfer ** 2 / 2  # two edges, each a triangle ring
    return (x1 - x0, y1 - y0, thickness), volume


def print_bbox_volume(bbox: Bbox, volume: float) -> None:
    print("bbox: %g × %g × %g (width × height × depth, height along up)" % bbox)
    print("volume: %.1f mm³" % volume)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("boltcircle", help="hole spacing and coordinates on a bolt circle")
    p.add_argument("--bcd", type=float, required=True, help="bolt circle diameter")
    p.add_argument("--n", type=int, required=True, help="number of holes")
    p.add_argument("--hole", type=float, required=True, help="hole diameter")
    p.add_argument("--start", type=float, default=0.0, help="angle of the first hole, degrees from +x")

    p = sub.add_parser("edge", help="hole-center-to-edge distance against the process minimum")
    p.add_argument("--hole", type=float, required=True, help="hole diameter")
    p.add_argument("--center", type=float, required=True, help="distance from hole center to the part edge")
    p.add_argument("--process", choices=sorted(MIN_EDGE_RATIO) + ["sheet"], required=True)
    p.add_argument("--bolted", action="store_true", help="hole carries a bolt load (min 1.5 × Ø)")
    p.add_argument("--thickness", type=float, help="sheet thickness (sheet metal only)")

    p = sub.add_parser("wall", help="wall left between two diameters against the process minimum")
    p.add_argument("--outer", type=float, required=True, help="outer diameter")
    p.add_argument("--inner", type=float, required=True, help="inner diameter")
    p.add_argument("--process", choices=sorted(MIN_WALL), required=True)

    p = sub.add_parser("plate", help="bbox and volume of a plate")
    p.add_argument("--l", type=float, required=True, help="length")
    p.add_argument("--w", type=float, required=True, help="width")
    p.add_argument("--t", type=float, required=True, help="thickness")
    p.add_argument("--corner-r", type=float, default=0.0, help="vertical corner radius")
    p.add_argument("--hole", action="append", default=[], help="'[Nx]D[:depth][,D:depth...]', repeatable; e.g. 4x5.5 or 16,22:4")

    p = sub.add_parser("profile", help="bbox and volume of an extruded outline, or tangent points of two circles")
    p.add_argument("--outline", help="'x,y; L x,y; A x,y c cx,cy ccw|cw; ...' (closes back to the first point)")
    p.add_argument("--t", type=float, help="extrusion depth")
    p.add_argument("--hole", action="append", default=[], help="'x,y,D' round through hole, repeatable")
    p.add_argument("--chamfer", type=float, default=0.0, help="c × 45° on both ends of every hole")
    p.add_argument("--tangent", help="'x1,y1,r1 x2,y2,r2': print the outer tangent points of two circles")

    p = sub.add_parser("revolve", help="bbox and volume of a turned part")
    p.add_argument("--profile", required=True, help="half-profile as 'r,y r,y ...' (r = radius from axis, y = height)")

    args = parser.parse_args(argv)
    try:
        return run(args)
    except ValueError as error:
        print("error: %s" % error, file=sys.stderr)
        return 2


def run(args: argparse.Namespace) -> int:
    if args.command == "boltcircle":
        gap, centers = bolt_circle(args.bcd, args.n, args.hole, args.start)
        print("gap between holes: %.2f" % gap)
        print("outer extent radius: %.2f" % (args.bcd / 2 + args.hole / 2))
        print("centers: " + "  ".join("(%.2f, %.2f)" % c for c in centers))
        if gap <= 0:
            print("FAIL: holes overlap")
            return 1
    elif args.command == "edge":
        ok, message = edge_ok(args.hole, args.center, args.process, args.bolted, args.thickness)
        print(("OK: " if ok else "FAIL: ") + message)
        return 0 if ok else 1
    elif args.command == "wall":
        thickness, minimum = wall(args.outer, args.inner), MIN_WALL[args.process]
        ok = thickness >= minimum
        print("%s: wall %.2f (min %.2f for %s)" % ("OK" if ok else "FAIL", thickness, minimum, args.process))
        return 0 if ok else 1
    elif args.command == "plate":
        print_bbox_volume(*plate(args.l, args.w, args.t, args.corner_r, args.hole))
    elif args.command == "profile":
        if args.tangent:
            (x1, y1, r1), (x2, y2, r2) = (tuple(map(float, c.split(","))) for c in args.tangent.split())
            for a, b in tangent_points((x1, y1), r1, (x2, y2), r2):
                print("tangent: (%.3f, %.3f) on circle 1 to (%.3f, %.3f) on circle 2" % (*a, *b))
        if args.outline:
            if args.t is None:
                raise ValueError("--outline needs --t")
            print_bbox_volume(*profile(args.outline, args.t, [tuple(map(float, h.split(","))) for h in args.hole], args.chamfer))
    elif args.command == "revolve":
        print_bbox_volume(*revolve(parse_profile(args.profile)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
