# Rear cover: pentagon plate, accessory boss, blind rear-journal bore. Model axes = assembly axes (front +Z).
from params import pentagon, case_apothem, journal_d

add_plane(base="front", offset_mm=-33, name="Plate plane")
add_extruded_profile_on_plane(points_mm=pentagon(case_apothem), plane="Plate plane", depth_mm=3, name="Plate")
add_boss_on_face(diameter_mm=30, face="-z", x_mm=0, y_mm=0, z_mm=-33, height_mm=16, name="Accessory boss")
add_hole_on_face(diameter_mm=journal_d + 0.4, face="+z", x_mm=0, y_mm=0, z_mm=-30, depth_mm=18, name="Journal bore")
expect(bodies=1, bbox=((-51.725, 51.725), (-54.387, 44), (-49, -30)))
add_chamfer(distance_mm=0.5, edges=[{"feature": "Plate", "min_length_mm": 20},
                                    {"within_mm": [[-16, -16, -49.5], [16, 16, -48.5]]}], name="Edges")
set_material(name="6061 Alloy")
expect(bodies=1)
