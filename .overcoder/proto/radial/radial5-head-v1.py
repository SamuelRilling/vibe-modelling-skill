# Cylinder head: finned revolve, rocker box reaching forward over the pushrod tubes, rear spark-plug boss and hole,
# 4 M4 rocker-box bolt heads. Axis +Y outward, front = +Z (engine front). Origin on the axis at the gasket face.
# Top-plane sketches: u = X, v = -Z; front-plane sketches: u = X, v = Y.
from params import circle, hexagon

add_revolved_profile(profile_mm=[[0, 0], [23, 0], [23, 2.5], [19, 2.5], [19, 3.5], [28, 3.5], [28, 5], [19, 5],
                                 [19, 6.5], [28, 6.5], [28, 8], [19, 8], [19, 9.5], [28, 9.5], [28, 11], [19, 11],
                                 [19, 12], [0, 12]], name="Head body")
expect(bodies=1, volume=20908.9)
add_plane(base="top", offset_mm=12, name="Box plane")
add_extruded_profile_on_plane(points_mm=[[-11, 10], [11, 10], [11, -42], [-11, -42]], plane="Box plane", depth_mm=6,
                              name="Rocker box")
add_plane(base="front", offset_mm=-29, name="Plug plane")
start, segments = circle(0, 6.5, 5)
add_sketch(plane="Plug plane", name="Plug boss sketch", start_mm=start, segments=segments)
extrude_sketch(sketch="Plug boss sketch", depth_mm=12, name="Plug boss")
add_hole_on_face(diameter_mm=8, face="-z", x_mm=0, y_mm=6.5, z_mm=-29, depth_mm=9, name="Plug hole")
add_plane(base="top", offset_mm=18, name="Bolt plane")
add_extruded_profile_on_plane(points_mm=hexagon(6, 0, 7), plane="Bolt plane", depth_mm=2.8, name="Box bolt")
add_mirror(plane="right", features=["Box bolt"], name="Box bolt mirror")
add_linear_pattern(count=2, spacing_mm=30, direction="+z", feature_name="Box bolt")
add_linear_pattern(count=2, spacing_mm=30, direction="+z", feature_name="Box bolt mirror")
expect(bodies=1, bbox=((-28, 28), (0, 20.8), (-29, 42)))
add_chamfer(distance_mm=0.5, edges=[{"within_mm": [[-11.5, 17.5, -42.5], [11.5, 18.5, 10.5]], "min_length_mm": 15},
                                    {"within_mm": [[-24, -0.5, -24], [24, 0.5, 24]], "min_length_mm": 140}], name="Edges")
set_material(name="6061 Alloy")
expect(bodies=1)
