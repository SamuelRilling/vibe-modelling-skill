# Master rod (cylinder 1): big end with front and rear hub flanges carrying 4 link pins, shank, small eye.
# Part axes = assembly axes at DRIVER 0°: rod along +Y, thickness along Z. Origin on the crankpin axis, mid-plane.
# Front-plane sketches: u = X, v = Y.
import math
from params import circle, slot_rod, master_l, link_r, link_pin_d, crankpin_d, piston_pin_d, flange_r

add_plane(base="front", offset_mm=-8, name="Rear flange plane")
start, segments = circle(0, 0, flange_r)
add_sketch(plane="Rear flange plane", name="Flange sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Flange sketch", depth_mm=4, name="Rear flange")
add_plane(base="front", offset_mm=-4, name="Body plane")
start, segments = slot_rod(12, 6.5, master_l, 4)
add_sketch(plane="Body plane", name="Body sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Body sketch", depth_mm=8, name="Body")
add_mirror(plane="front", features=["Rear flange"], name="Front flange")
add_hole_on_face(diameter_mm=crankpin_d + 0.2, face="+z", x_mm=0, y_mm=0, z_mm=8, name="Big-end bore")
add_hole_on_face(diameter_mm=piston_pin_d + 0.2, face="+z", x_mm=0, y_mm=master_l, z_mm=4, name="Small-end bore")
# Link pin seed (pattern axis: the big-end bore) for cylinder 2 (162°); copy k at 72·(k−1)° counter-clockwise seen from the front, k = 1 is the seed;
# copy 5 (90°) lies inside the shank.
a = math.radians(162)
start, segments = circle(link_r * math.cos(a), link_r * math.sin(a), link_pin_d / 2)
add_sketch(plane="Body plane", name="Link pin sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Link pin sketch", depth_mm=8, name="Link pin")
add_circular_pattern(count=5, center_x_mm=0, center_y_mm=0, feature_name="Link pin")
expect(bodies=1, bbox=((-26, 26), (-26, 62.5), (-8, 8)))
add_chamfer(distance_mm=0.3, edges=[{"feature": "Rear flange", "min_length_mm": 100},
                                    {"feature": "Front flange", "min_length_mm": 100}], name="Edges")
set_material(name="AISI 4340 Steel, normalized")
expect(bodies=1)
