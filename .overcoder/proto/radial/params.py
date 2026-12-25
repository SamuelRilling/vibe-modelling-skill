"""Shared sizes and mechanism maths of the 5-cylinder radial (mm, degrees). Run it to print the checks."""
import math

INTERFACES = ["bore_d", "crankpin_d", "journal_d", "link_pin_d", "piston_pin_d", "throw", "master_l", "link_r", "link_l",
              "case_apothem", "deck_r", "cam_apothem"]

N = 5
bore_d = 30.0          # cylinder bore
throw = 13.0           # crank throw, stroke 26
master_l = 56.0        # master rod, crankpin to piston pin
link_r = 20.0          # link-pin circle on the master rod
link_l = 36.0          # articulated rod, link pin to piston pin (chosen below)
crankpin_d = 16.0
journal_d = 16.0
link_pin_d = 6.0
piston_pin_d = 7.0
case_apothem = 44.0    # crankcase flat = barrel seat
deck_r = 82.0          # barrel top = head seat
cam_apothem = 36.0     # cam-housing flat = pushrod-tube seat
piston_d = bore_d - 0.4
crown_h = 12.0         # pin axis to crown
skirt_h = 14.0         # pin axis to skirt bottom
flange_r = 26.0        # master-rod hub flange radius
counterweight_r = 26.0


def cyl_angle(k):      # cylinder k = 1..5, CCW seen from the front, k = 1 up
    return 90.0 + 72.0 * (k - 1)


def unit(a):
    return math.cos(math.radians(a)), math.sin(math.radians(a))


def solve(theta, ll=None):
    """Positions at crank angle theta (CCW from front, 0 = crankpin up): crankpin C, master angle, pins p[k] (radius of
    each piston pin), link pins."""
    ll = link_l if ll is None else ll
    c = (-throw * math.sin(math.radians(theta)), throw * math.cos(math.radians(theta)))
    ym = c[1] + math.sqrt(master_l ** 2 - c[0] ** 2)
    rod = math.degrees(math.atan2(ym - c[1], -c[0]))          # direction of the master rod
    pins, links = {1: ym}, {}
    for k in range(2, N + 1):
        lx, ly = unit(rod + 72.0 * (k - 1))
        lp = (c[0] + link_r * lx, c[1] + link_r * ly)
        ux, uy = unit(cyl_angle(k))
        b = lp[0] * ux + lp[1] * uy
        pins[k] = b + math.sqrt(ll ** 2 - (lp[0] ** 2 + lp[1] ** 2 - b * b))
        links[k] = lp
    return c, rod, pins, links


def sweep(ll=None, step=1.0):
    out = {k: [] for k in range(1, N + 1)}
    for i in range(int(360 / step)):
        _, _, p, _ = solve(i * step, ll)
        for k in p:
            out[k].append(p[k])
    return out


def rect_dist(pt, k, p):
    """Distance from point pt to piston k's body rectangle (in the cylinder plane)."""
    ux, uy = unit(cyl_angle(k))
    a = pt[0] * ux + pt[1] * uy
    t = -pt[0] * uy + pt[1] * ux
    da = max(p - skirt_h - a, 0, a - (p + crown_h))
    dt = max(abs(t) - piston_d / 2, 0)
    return math.hypot(da, dt)


if __name__ == "__main__":
    for ll in (34.0, 35.0, 36.0, 37.0):
        s = sweep(ll)
        print(f"link_l {ll}: " + "  ".join(f"k{k} {min(v):.2f}..{max(v):.2f}" for k, v in s.items()))
    s = sweep()
    print("stroke per cylinder:", {k: round(max(v) - min(v), 2) for k, v in s.items()})
    print("crown at TDC (deck", deck_r, "):", {k: round(max(v) + crown_h, 2) for k, v in s.items()})
    print("skirt bottom min:", round(min(min(v) for v in s.values()) - skirt_h, 2), "vs counterweight", counterweight_r)
    worst, rod_angle = 1e9, 0
    for i in range(360):
        c, rod, p, links = solve(i)
        worst = min(worst, min(rect_dist(c, k, p[k]) for k in p) - flange_r)
        rod_angle = max(rod_angle, abs(rod - 90))
        for k, lp in links.items():
            ux, uy = unit(cyl_angle(k))
            px, py = p[k] * ux, p[k] * uy
            ang = math.degrees(math.atan2(py - lp[1], px - lp[0]))
            rod_angle = max(rod_angle, abs((ang - cyl_angle(k) + 180) % 360 - 180))
    print(f"master flange to piston bodies, min gap {worst:.2f}")
    print(f"max rod angle to its cylinder axis {rod_angle:.2f}; skirt offset at bottom {skirt_h*math.sin(math.radians(rod_angle))+4:.2f} vs inner r {piston_d/2-2:.2f}")
    print("hub reach from axis:", throw + flange_r, "vs case bore r 41")
    for th in (0, 90, 180, 270):
        print(th, {k: round(v, 3) for k, v in solve(th)[2].items()})


# --- Shapes shared by the part files (sketch [u, v] in the plane's own axes) ---------------------------

def pentagon(apothem):
    """Pentagon with a flat square to each cylinder (flat k faces cylinder k): front-plane [X, Y] points."""
    corner = apothem / math.cos(math.radians(36))
    return [[corner * math.cos(math.radians(a)), corner * math.sin(math.radians(a))] for a in (54, 126, 198, 270, 342)]


def hexagon(cu, cv, af, first_deg=0.0):
    """Hexagon of across-flats af centred at (cu, cv); first corner at first_deg (0: corners along u)."""
    r = af / math.sqrt(3)
    return [[cu + r * math.cos(math.radians(first_deg + 60 * i)), cv + r * math.sin(math.radians(first_deg + 60 * i))]
            for i in range(6)]


def circle(cu, cv, r):
    """add_sketch arguments (start, segments) of a full circle as two arcs."""
    return [cu + r, cv], [{"arc": [cu - r, cv], "through": [cu, cv + r]}, {"arc": [cu + r, cv], "through": [cu, cv - r]}]


def slot_rod(r1, r2, length, half):
    """Rod outline: eye r1 at (0, 0), eye r2 at (0, length), straight shank of half-width `half`."""
    y1, y2 = math.sqrt(r1 ** 2 - half ** 2), length - math.sqrt(r2 ** 2 - half ** 2)
    return [half, y1], [{"line": [half, y2]}, {"arc": [-half, y2], "through": [0, length + r2]},
                        {"line": [-half, y1]}, {"arc": [half, y1], "through": [0, -r1]}]


# crank web: hull of the counterweight circle (cw_x, 0) r cw_r and the crankpin lobe (throw, 0) r lobe_r
cw_x, cw_r, lobe_r = -6.0, 20.0, 12.0


def web():
    d = float(throw) - cw_x
    phi = math.acos((cw_r - lobe_r) / d)
    ta = (cw_x + cw_r * math.cos(phi), cw_r * math.sin(phi))
    tb = (float(throw) + lobe_r * math.cos(phi), lobe_r * math.sin(phi))
    return [ta[0], ta[1]], [{"line": [tb[0], tb[1]]}, {"arc": [tb[0], -tb[1]], "through": [float(throw) + lobe_r, 0]},
                            {"line": [ta[0], -ta[1]]}, {"arc": [ta[0], ta[1]], "through": [cw_x - cw_r, 0]}]
