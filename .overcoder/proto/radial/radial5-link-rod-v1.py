# Articulated rod (cylinders 2-5): big eye on a master-rod link pin, small eye on the piston pin.
# Rod along +Y, thickness along Z. Origin on the big-eye axis, mid-plane. Front-plane sketches: u = X, v = Y.
from params import slot_rod, link_l, link_pin_d, piston_pin_d

add_plane(base="front", offset_mm=-3.8, name="Body plane")
start, segments = slot_rod(6, 6.5, link_l, 3.5)
add_sketch(plane="Body plane", name="Body sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Body sketch", depth_mm=7.6, name="Body")
add_hole_on_face(diameter_mm=link_pin_d + 0.2, face="+z", x_mm=0, y_mm=0, z_mm=3.8, name="Big-eye bore")
add_hole_on_face(diameter_mm=piston_pin_d + 0.2, face="+z", x_mm=0, y_mm=link_l, z_mm=3.8, name="Small-eye bore")
expect(bodies=1, bbox=((-6.5, 6.5), (-6, 42.5), (-3.8, 3.8)), volume=2616.3)
add_chamfer(distance_mm=0.3, edges="all", name="Edges")
set_material(name="AISI 4340 Steel, normalized")
expect(bodies=1)
