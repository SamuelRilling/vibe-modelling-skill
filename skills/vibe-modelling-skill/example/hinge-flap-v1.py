# Flap: the leaf that turns, with the middle knuckle and the knob's hole. Origin on the pin axis at mid-height.
from params import *

row = knuckle_h / 2 - play
add_plane(base="front", offset_mm=back_z, name="Back plane")
add_extruded_profile_on_plane(plane="Back plane", depth_mm=leaf_t, name="Leaf", points_mm=[
    [leaf_w, -leaf_h / 2], [edge_x, -leaf_h / 2], [edge_x, -row], [0, -row],
    [0, row], [edge_x, row], [edge_x, leaf_h / 2], [leaf_w, leaf_h / 2]])
expect(bodies=1, volume=((leaf_w - edge_x) * leaf_h + edge_x * 2 * row) * leaf_t)
add_revolved_profile(profile_mm=[[0, -row], [knuckle_r, -row], [knuckle_r, row], [0, row]], name="Knuckle")
add_hole_on_face(diameter_mm=pin_d + play, face="+y", x_mm=0, y_mm=row, z_mm=0, name="Pin bore")
add_hole_on_face(diameter_mm=stem_d + play, face="+z", x_mm=knob_x, y_mm=0, z_mm=front_z, name="Knob hole")
for n, y in enumerate((screw_y, -screw_y), 1):
    add_hole_on_face(diameter_mm=screw_d, face="+z", x_mm=screw_x, y_mm=y, z_mm=front_z, name=f"Screw hole {n}")
set_material(name="AISI 304")
expect(bodies=1, bbox=((-knuckle_r, leaf_w), (-leaf_h / 2, leaf_h / 2), (back_z, knuckle_r)))
