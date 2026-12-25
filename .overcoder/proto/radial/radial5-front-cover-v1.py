# Front cover: pentagon plate, pentagon cam housing (pushrod-tube seats on its flats), nose with the front journal bore,
# 10 cover-bolt heads. Model axes = assembly axes (front +Z). Origin on the crank axis in the cylinder plane.
from params import pentagon, hexagon, case_apothem, cam_apothem, journal_d

plate_z = 30
add_plane(base="front", offset_mm=plate_z, name="Plate plane")
add_extruded_profile_on_plane(points_mm=pentagon(case_apothem), plane="Plate plane", depth_mm=3, name="Plate")
add_plane(base="front", offset_mm=plate_z + 3, name="Cam plane")
add_extruded_profile_on_plane(points_mm=pentagon(cam_apothem), plane="Cam plane", depth_mm=8, name="Cam housing")
add_boss_on_face(diameter_mm=30, face="+z", x_mm=0, y_mm=0, z_mm=plate_z + 11, height_mm=12, name="Nose")
add_hole_on_face(diameter_mm=journal_d + 0.4, face="+z", x_mm=0, y_mm=0, z_mm=plate_z + 23, name="Shaft bore")
# M4 bolt heads (7 AF x 2.8) on the plate rim, 2 per flat at +-16, flats square to the radius; front-plane u = X, v = Y
add_extruded_profile_on_plane(points_mm=hexagon(16, 40, 7), plane="Cam plane", depth_mm=2.8, name="Cover bolt")
add_mirror(plane="right", features=["Cover bolt"], name="Cover bolt mirror")
add_circular_pattern(count=5, center_x_mm=0, center_y_mm=0, feature_name="Cover bolt")
add_circular_pattern(count=5, center_x_mm=0, center_y_mm=0, feature_name="Cover bolt mirror")
expect(bodies=1, bbox=((-51.725, 51.725), (-54.387, 44), (30, 53)))
add_chamfer(distance_mm=0.5, edges=[{"feature": "Plate", "min_length_mm": 20},
                                    {"within_mm": [[-16, -16, 52.5], [16, 16, 53.5]]}], name="Edges")
set_material(name="6061 Alloy")
expect(bodies=1)
