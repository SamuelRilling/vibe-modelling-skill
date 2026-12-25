from params import *

add_plane(base="front", offset_mm=-8, name="Web plane")
start, segments = link(crank_r, 14)
add_sketch(plane="Web plane", name="Web sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Web sketch", depth_mm=8, name="Web")
add_boss_on_face(diameter_mm=shaft_d, face="-z", x_mm=0, y_mm=0, z_mm=-8, height_mm=bearing_w + 2, name="Shaft")
add_boss_on_face(diameter_mm=pin_d, face="+z", x_mm=crank_r, y_mm=0, z_mm=0, height_mm=10, name="Crankpin")
set_material(name="AISI 1045 Steel, cold drawn")
expect(bodies=1, bbox=((-14, crank_r + 14), (-14, 14), (-8 - bearing_w - 2, 10)))
