from params import *

add_plane(base="front", offset_mm=base_front - base_t, name="Back plane")
right, h = base_left + base_w, base_h / 2
add_extruded_profile_on_plane(plane="Back plane", depth_mm=base_t, name="Bed",
                              points_mm=[[base_left, -h], [right, -h], [right, h], [base_left, h]])
add_hole_on_face(diameter_mm=bearing_d, face="+z", x_mm=0, y_mm=0, z_mm=base_front, depth_mm=bearing_w, name="Bearing seat")
rail = [[x, y, base_front] for x, y in ((140, slot_h / 2), (400, slot_h / 2), (400, slot_h / 2 + 10), (140, slot_h / 2 + 10))]
add_extruded_profile_on_face(points_mm=rail, face="+z", depth_mm=8, name="Rail")
add_mirror(plane="top", features=["Rail"], name="Lower rail")
set_material(name="Gray Cast Iron")
expect(bodies=1, bbox=((base_left, right), (-h, h), (base_front - base_t, base_front + 8)))
