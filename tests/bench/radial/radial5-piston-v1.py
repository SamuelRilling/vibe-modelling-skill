# Piston: crown up (+Y), 2 ring grooves, pin along Z built in, pin bosses. Origin on the pin axis.
# Front-plane sketches: u = X, v = Y.
from params import circle, piston_d, piston_pin_d, crown_h, skirt_h

r, g = piston_d / 2, piston_d / 2 - 1
add_revolved_profile(profile_mm=[[0, crown_h], [r, crown_h], [r, 10.5], [g, 10.5], [g, 9.3], [r, 9.3], [r, 8], [g, 8],
                                 [g, 6.8], [r, 6.8], [r, -skirt_h], [r - 2, -skirt_h], [r - 2, crown_h - 3],
                                 [0, crown_h - 3]], name="Piston body")
expect(bodies=1, volume=5837.3)
add_plane(base="front", offset_mm=-13, name="Pin plane")
start, segments = circle(0, 0, piston_pin_d / 2)
add_sketch(plane="Pin plane", name="Pin sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Pin sketch", depth_mm=26, name="Piston pin")
add_plane(base="front", offset_mm=4.2, name="Boss plane")
start, segments = circle(0, 0, 6)
add_sketch(plane="Boss plane", name="Boss sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Boss sketch", depth_mm=9, name="Pin boss")
add_mirror(plane="front", features=["Pin boss"], name="Rear pin boss")
expect(bodies=1, bbox=((-14.8, 14.8), (-14, 12), (-14.8, 14.8)))
add_chamfer(distance_mm=0.3, edges=[{"within_mm": [[-15, 11.5, -15], [15, 12.5, 15]]},
                                    {"within_mm": [[-15, -14.5, -15], [15, -13.5, 15]]}], name="Edges")
set_material(name="2024-T4")
expect(bodies=1)
