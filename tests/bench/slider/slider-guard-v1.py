# Guard over the crank, on two posts beside its circle.
from params import *

add_plane(base="front", offset_mm=12, name="Plate plane")
add_extruded_profile_on_plane(plane="Plate plane", depth_mm=3, name="Plate", points_mm=[[-130, -118], [130, -118], [130, 118], [-130, 118]])
for n, y in enumerate((30, -30), 1):
    add_boss_on_face(diameter_mm=8, face="-z", x_mm=-125, y_mm=y, z_mm=12, height_mm=12 - base_front, name=f"Post {n}")
set_material(name="1060 Alloy")
expect(bodies=1, bbox=((-130, 130), (-118, 118), (base_front, 15)))
