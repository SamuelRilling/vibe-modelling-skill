# Knob: turned part, axis +Y, its stem goes down into the flap. Origin on the axis at the seat.
from params import *

r, neck_r, neck_h, head_r, head_h = stem_d / 2, 3.5, 5.0, 6.0, 5.0
top = neck_h + head_h
add_revolved_profile(name="Knob body", profile_mm=[
    [0, -leaf_t], [r, -leaf_t], [r, 0], [neck_r, 0], [neck_r, neck_h], [head_r, neck_h], [head_r, top], [0, top]])
add_fillet(radius_mm=1, edges={"within_mm": [[-head_r, top, -head_r], [head_r, top, head_r]]}, name="Top round")
set_material(name="Brass")
expect(bodies=1, bbox=((-head_r, head_r), (-leaf_t, top), (-head_r, head_r)))
