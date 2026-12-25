"""Write radial5-engine-v1.assembly.txt from params.py: poses at DRIVER 0°, mates, explode, render, EXPECT."""
import math
from pathlib import Path

import params as P

ANGLES = (0, 90, 180, 270)


def f(v):
    return f"{v:.6f}".replace("-0.000000", "0.000000")


def placed(name, x, y, z, rx=0.0, ry=0.0, rz=0.0):
    rot = f" · rotated ({f(rx)}, {f(ry)}, {f(rz)})°" if any((rx, ry, rz)) else ""
    return f"  {name} · at ({f(x)}, {f(y)}, {f(z)}) mm{rot}"


def piston_origin(k, theta):
    ux, uy = P.unit(P.cyl_angle(k))
    p = P.solve(theta)[2][k]
    return p * ux, p * uy, 0.0


cyl = range(1, P.N + 1)
links = range(2, P.N + 1)
alpha = {k: 72.0 * (k - 1) for k in cyl}
u = {k: P.unit(P.cyl_angle(k)) for k in cyl}
t = {k: P.unit(alpha[k]) for k in cyl}          # the cylinder's part +X (tangential)
tubes = [(k, s) for k in cyl for s in ("a", "b")]

comps = ["crankcase = crankcase v1", "front-cover = front-cover v1", "rear-cover = rear-cover v1",
         "crank-rear = crank-rear v1", "crank-front = crank-front v1", "master = master-rod v1"]
comps += [f"link{k} = link-rod v1" for k in links] + [f"piston{k} = piston v1" for k in cyl]
comps += [f"barrel{k} = barrel v1" for k in cyl] + [f"head{k} = head v1" for k in cyl]
comps += [f"plug{k} = spark-plug v1" for k in cyl] + [f"tube{k}{s} = pushrod-tube v1" for k, s in tubes]

mates = ["crank-rear.Rear journal axis concentric crankcase.Bore axis",
         "crank-rear.top plane coincident crankcase.front plane",
         "crank-front.Crankpin bore axis concentric crank-rear.Crankpin axis",
         "crank-front.top plane coincident crank-rear.top plane",
         "crank-front.right plane parallel crank-rear.right plane",
         "master.Big-end bore axis concentric crank-rear.Crankpin axis",
         "master.front plane coincident crankcase.front plane"]
for k in links:
    mates += [f"link{k}.Big-eye bore axis concentric master.Link pin #{k - 1} axis",
              f"link{k}.front plane coincident crankcase.front plane"]
for k in cyl:
    rod = "master.Small-end bore" if k == 1 else f"link{k}.Small-eye bore"
    mates += [f"piston{k}.Piston body axis concentric crankcase.Cylinder seat #{k} axis",
              f"piston{k}.Piston pin axis concentric {rod} axis"]

c, rod_dir, pins, link_pins = P.solve(0)
pose = [placed("front-cover", 0, 0, 0), placed("rear-cover", 0, 0, 0),
        placed("crank-rear", 0, 0, 0, -90, 0, 90), placed("crank-front", 0, 0, 0, -90, 0, 90),
        placed("master", c[0], c[1], 0, 0, 0, rod_dir - 90)]
for k in links:
    lp = link_pins[k]
    px, py = pins[k] * u[k][0], pins[k] * u[k][1]
    pose.append(placed(f"link{k}", lp[0], lp[1], 0, 0, 0, (math.degrees(math.atan2(py - lp[1], px - lp[0])) - 90 + 180) % 360 - 180))
for k in cyl:
    pose.append(placed(f"piston{k}", *piston_origin(k, 0), 0, 0, alpha[k]))
for k in cyl:
    pose.append(placed(f"barrel{k}", P.case_apothem * u[k][0], P.case_apothem * u[k][1], 0, 0, 0, alpha[k]))
for k in cyl:
    pose.append(placed(f"head{k}", P.deck_r * u[k][0], P.deck_r * u[k][1], 0, 0, 0, alpha[k]))
plug_r = P.deck_r + 6.5                       # plug boss axis height on the head
for k in cyl:
    pose.append(placed(f"plug{k}", plug_r * u[k][0], plug_r * u[k][1], -29, -90, 0, alpha[k]))
for k, s in tubes:
    side = 6 if s == "a" else -6
    x = P.cam_apothem * u[k][0] + side * t[k][0]
    y = P.cam_apothem * u[k][1] + side * t[k][1]
    pose.append(placed(f"tube{k}{s}", x, y, 37, 0, 0, alpha[k]))

explode = [f"  1. plug{k} · back · 30" for k in cyl]
explode += [f"  2. head{k} · outward along head{k}.Head body axis · 110" for k in cyl]
explode += [f"  3. tube{k}{s} · outward along tube{k}{s}.Tube axis · 50" for k, s in tubes]
explode += [f"  4. barrel{k} · outward along barrel{k}.Barrel axis · 90" for k in cyl]
explode += [f"  5. piston{k} · outward along piston{k}.Piston body axis · 30" for k in cyl]
explode += ["  6. front-cover · front · 150", "  6. rear-cover · back · 130", "  7. crank-front · front · 100"]
explode += ["  8. master · front · 60"] + [f"  8. link{k} · front · 60" for k in links]
explode += ["  9. crank-rear · back · 90"]

colours = ["crankcase = #b9bdc1 · transparent 0.75", "front-cover = #aeb2b6 · transparent 0.75",
           "rear-cover = #aeb2b6", "crank-rear = #5d6167", "crank-front = #5d6167", "master-rod = #7a3328",
           "link-rod = #9aa0a7", "piston = #d4d6d8", "barrel = #3c3f43 · transparent 0.7", "head = #c3c6c9",
           "spark-plug = #ece8df", "pushrod-tube = #a3a8ad"]


def origins(k):
    return " / ".join("(%s)" % ", ".join(f"{v:.3f}" for v in piston_origin(k, a)) for a in ANGLES)


lines = ["ASSEMBLY: engine v1 · ground crankcase · units mm · file radial5-engine-v1",
         "COMPONENTS:", *("  " + x for x in comps),
         "MATES:", *("  " + x for x in mates),
         "PLACED:", *pose,
         "FREE: the crankshaft halves turn about the crank axis; the rods swing; the pistons slide in their barrels",
         "DRIVER: angle crank-rear.right plane to crankcase.top plane · 0° = crankpin up, piston 1 at top dead centre"
         " · positive = counter-clockwise seen from the front",
         "EXPLODE:", *explode,
         "COLOURS:", *("  " + x for x in colours),
         "RENDER: radial5-engine-v1.gif · view from (0.25, 0.35, 1) to (1, 0.6, 1.1) · turn 360°",
         f"EXPECT: {len(comps)} components · {len(mates) + 1} mates · no interference at DRIVER "
         f"{'/'.join(map(str, ANGLES))}° · piston1 origin at {origins(1)} · piston2 origin at {origins(2)}"]
Path(__file__).with_name("radial5-engine-v1.assembly.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{len(comps)} components, {len(mates) + 1} mates")
