# Front crank half: front web clamped on the crankpin, front journal, propeller flange with 6 M6 bolt heads.
# Same axes as the rear half: crank axis = part Y (part -Y = engine front, flange at the bottom), part +X toward the
# crankpin. Origin on the crank axis in the cylinder plane. Top-plane sketches: u = X, v = -Z.
from params import web, hexagon, throw, journal_d, crankpin_d

add_revolved_profile(profile_mm=[[0, -59], [23, -59], [23, -54], [journal_d / 2, -54], [journal_d / 2, -14.2],
                                 [0, -14.2]], name="Front shaft")
expect(bodies=1, volume=16311.8)
add_plane(base="top", offset_mm=-14.2, name="Web plane")
start, segments = web()
add_sketch(plane="Web plane", name="Web sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Web sketch", depth_mm=6, name="Front web")
add_hole_on_face(diameter_mm=crankpin_d, face="+y", x_mm=throw, y_mm=-8.2, z_mm=0, depth_mm=5, name="Crankpin bore")
add_plane(base="top", offset_mm=-59, name="Hub plane")
add_extruded_profile_on_plane(points_mm=hexagon(16, 0, 10, 30), plane="Hub plane", depth_mm=4, reverse=True, name="Hub bolt")
add_circular_pattern(count=6, center_x_mm=0, center_y_mm=-34.1, feature_name="Hub bolt")
expect(bodies=1, bbox=((-26, 25), (-63, -8.2), (-23, 23)))
add_chamfer(distance_mm=0.5, edges=[{"within_mm": [[-24, -59.5, -24], [24, -53.5, 24]], "min_length_mm": 100},
                                    {"feature": "Front web", "min_length_mm": 10}], name="Edges")
set_material(name="AISI 4340 Steel, normalized")
expect(bodies=1)
