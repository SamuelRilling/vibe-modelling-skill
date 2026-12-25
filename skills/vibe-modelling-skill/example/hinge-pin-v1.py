# Pin: turned part, axis +Y, head on top. Origin at mid-height of the hinge.
import math
from params import *

r, head_r, head_h = pin_d / 2, 4.0, 2.0
add_revolved_profile(name="Pin body", profile_mm=[
    [0, -leaf_h / 2], [r, -leaf_h / 2], [r, leaf_h / 2], [head_r, leaf_h / 2], [head_r, leaf_h / 2 + head_h], [0, leaf_h / 2 + head_h]])
expect(bodies=1, volume=math.pi * (r ** 2 * leaf_h + head_r ** 2 * head_h))
set_material(name="AISI 1020")
expect(bbox=((-head_r, head_r), (-leaf_h / 2, leaf_h / 2 + head_h), (-head_r, head_r)))
