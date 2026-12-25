# Rear crank half: rear journal, rear web with counterweight, crankpin. Turned-part convention: crank axis = part Y,
# head (web) at the bottom; part +Y points to the engine's rear, part +X toward the crankpin.
# Origin on the crank axis in the cylinder plane. Top-plane sketches: u = X, v = -Z.
from params import web, throw, journal_d, crankpin_d

add_revolved_profile(profile_mm=[[0, 14.2], [journal_d / 2, 14.2], [journal_d / 2, 47], [0, 47]], name="Rear journal")
expect(bodies=1, volume=6594.8)
add_plane(base="top", offset_mm=8.2, name="Web plane")
start, segments = web()
add_sketch(plane="Web plane", name="Web sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Web sketch", depth_mm=6, name="Rear web")
add_boss_on_face(diameter_mm=crankpin_d, face="-y", x_mm=throw, y_mm=8.2, z_mm=0, height_mm=21.2, name="Crankpin")
expect(bodies=1, bbox=((-26, 25), (-13, 47), (-20, 20)))
add_chamfer(distance_mm=0.5, edges=[{"within_mm": [[-9, 46.5, -9], [9, 47.5, 9]]},
                                    {"within_mm": [[4, -13.5, -9], [22, -12.5, 9]]},
                                    {"within_mm": [[-27, 14, -21], [26, 14.4, 21]]}], name="Edges")
set_material(name="AISI 4340 Steel, normalized")
expect(bodies=1)
