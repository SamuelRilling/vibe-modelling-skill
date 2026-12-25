"""Write slider-machine-v1.assembly.txt from params.py."""
import math
from pathlib import Path

import params as P

ANGLES = (0, 90, 180, 270)
crankpins = [(P.crank_r * math.cos(math.radians(a)), P.crank_r * math.sin(math.radians(a)), 0) for a in ANGLES]
sliders = [(P.slider_x(a), 0, 0) for a in ANGLES]


def at(point):
    return "(%s)" % ", ".join(f"{v + 0:.6f}" for v in point)


text = f"""ASSEMBLY: machine v1 · ground base · units mm · file slider-machine-v1
COMPONENTS:
  base = base v1
  bearing = 608-2RS, bought
  crank = crank v1
  rod = rod v1
  slider = block v1
  guard = guard v1
MATES:
  crank.Shaft axis concentric bearing.Bore axis
  crank.front plane coincident base.front plane
  rod.Crank eye axis concentric crank.Crankpin axis
  rod.front plane coincident base.front plane
  slider.Wrist pin axis concentric rod.Slider eye axis
  slider.top plane coincident base.top plane
  slider.front plane coincident base.front plane
PLACED:
  bearing · at {at((0, 0, P.base_front - P.bearing_w / 2))} mm · rotated (90, 0, 0)°
  crank · at (0, 0, 0) mm
  rod · at {at(crankpins[0])} mm
  slider · at {at(sliders[0])} mm
  guard · at (0, 0, 0) mm
MOVES: crank, rod, slider
DRIVER: angle crank.top plane to base.top plane · 0° = crank towards the slider · positive = counter-clockwise seen from the front
EXPLODE:
  1. guard · front · 280
  2. rod · front · 190
  3. slider · front · 110
  4. crank · front · 110
  5. bearing · front · 40
COLOURS:
  base = #5f6f7d
  608-2RS = #c9ccd0
  crank = #8d2f2a
  rod = #b8bdc3
  block = #c08a3e
  guard = #a9c4d6 · see-through
RENDER: slider-machine-v1.gif · view from (0.3, 0.5, 1) to (1, 0.6, 1)
EXPECT: 6 components · 8 mates · no interference at DRIVER {"/".join(map(str, ANGLES))}° \
· rod origin at {" / ".join(map(at, crankpins))} · slider origin at {" / ".join(map(at, sliders))}
"""
Path(__file__).with_name("slider-machine-v1.assembly.txt").write_text(text, encoding="utf-8")
