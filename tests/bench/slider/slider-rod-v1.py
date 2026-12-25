from params import *

add_plane(base="front", offset_mm=1, name="Back plane")
start, segments = link(rod_l, 11)
add_sketch(plane="Back plane", name="Bar sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Bar sketch", depth_mm=8, name="Bar")
add_hole_on_face(diameter_mm=pin_d, face="+z", x_mm=0, y_mm=0, z_mm=9, name="Crank eye")
add_hole_on_face(diameter_mm=pin_d, face="+z", x_mm=rod_l, y_mm=0, z_mm=9, name="Slider eye")
set_material(name="6061 Alloy")
expect(bodies=1, bbox=((-11, rod_l + 11), (-11, 11), (1, 9)))
