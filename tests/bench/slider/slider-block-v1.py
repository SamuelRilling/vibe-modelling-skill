from params import *

w, h = 30, slot_h / 2
add_plane(base="front", offset_mm=base_front, name="Back plane")
add_extruded_profile_on_plane(plane="Back plane", depth_mm=-base_front, name="Block", points_mm=[[-w, -h], [w, -h], [w, h], [-w, h]])
add_boss_on_face(diameter_mm=pin_d, face="+z", x_mm=0, y_mm=0, z_mm=0, height_mm=10, name="Wrist pin")
set_material(name="Tin Bearing Bronze")
expect(bodies=1, bbox=((-w, w), (-h, h), (base_front, 10)))
