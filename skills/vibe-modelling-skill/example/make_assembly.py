"""Write hinge-assembly-v1.assembly.txt: every pose and position is computed from params.py."""
import math
from pathlib import Path

from params import front_z, knob_x

ANGLES = (0, 40, 80, 120)  # the hinge's own range

components = ["base = base v1", "pin = pin v1", "flap = flap v1", "knob = knob v1"]
mates = ["flap.Pin bore axis concentric pin.Pin body axis",
         "flap.top plane coincident base.top plane",
         "knob.Knob body axis concentric flap.Knob hole axis",
         "knob.top plane coincident flap.Leaf front face",
         "knob.right plane parallel flap.right plane"]


def block(lines):
    return "\n".join("  " + line for line in lines)


def at(point):
    return "(%s)" % ", ".join(f"{v + 0:.6f}" for v in point)


def knob_origin(angle):
    """The knob's seat on the flap, turned clockwise seen from the top: +X goes to +Z."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return knob_x * c - front_z * s, 0, knob_x * s + front_z * c


text = f"""ASSEMBLY: hinge v1 · ground base · units mm · file hinge-assembly-v1
COMPONENTS:
{block(components)}
MATES:
{block(mates)}
PLACED:
  pin · at (0, 0, 0) mm
  flap · at (0, 0, 0) mm
  knob · at {at(knob_origin(0))} mm · rotated (90, 0, 0)°
MOVES: flap, knob
DRIVER: angle flap.front plane to base.front plane · 0° = lying flat · positive = clockwise seen from the top
EXPLODE:
  1. knob · front · 50
  2. pin · up · 75
  3. flap · right · 30
  3. knob · right · 30
COLOURS:
  base = #8f969d
  pin = #4a4f55
  flap = #b9c0c7
  knob = #c79a3b
RENDER: hinge-assembly-v1.gif · view from (0.6, 0.6, 1) · turn {ANGLES[-1]}°
EXPECT: {len(components)} components · {len(mates) + 1} mates · no interference at DRIVER {"/".join(map(str, ANGLES))}° \
· knob origin at {" / ".join(at(knob_origin(a)) for a in ANGLES)}
"""
Path(__file__).with_name("hinge-assembly-v1.assembly.txt").write_text(text, encoding="utf-8")
