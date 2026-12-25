# Cylinder barrel: one revolve (spigot, base flange, 7 cooling fins, top flange), 5 M5 hold-down nuts.
# Axis +Y outward; origin on the axis at the base-flange bottom face (seats on the crankcase flat).
# Top-plane sketches: u = X, v = -Z.
from params import hexagon, bore_d, deck_r, case_apothem

top = deck_r - case_apothem   # 38
fins = [p for i in range(7) for y in [10 + 3.5 * i] for p in ([18, y], [27, y], [27, y + 1.5], [18, y + 1.5])]
add_revolved_profile(profile_mm=[[bore_d / 2, -3], [16.8, -3], [16.8, 0], [28, 0], [28, 4], [18, 4], *fins,
                                 [18, top - 2], [23, top - 2], [23, top], [bore_d / 2, top]], name="Barrel")
expect(bodies=1, volume=32786.4)
add_plane(base="top", offset_mm=4, name="Nut plane")
add_extruded_profile_on_plane(points_mm=hexagon(23, 0, 8, 30), plane="Nut plane", depth_mm=4, name="Hold-down nut")
add_circular_pattern(count=5, center_x_mm=0, center_y_mm=17.5, feature_name="Hold-down nut")
expect(bodies=1, bbox=((-28, 28), (-3, 38), (-28, 28)))
add_chamfer(distance_mm=0.5, edges={"within_mm": [[-29, -0.5, -29], [29, 4.5, 29]], "min_length_mm": 170}, name="Edges")
set_material(name="AISI 4130 Steel, normalized at 870C")
expect(bodies=1)
