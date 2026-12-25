# Crankcase: pentagon ring, ground part. Model axes = assembly axes: crank axis Z (front +Z), cylinder 1 up (+Y).
# Origin on the crank axis in the cylinder plane; symmetric about the front plane except the seats, open to the front.
from params import pentagon, case_apothem

depth = 60
add_plane(base="front", offset_mm=-depth / 2, name="Base plane")
add_extruded_profile_on_plane(points_mm=pentagon(case_apothem), plane="Base plane", depth_mm=depth, name="Case")
add_hole_on_face(diameter_mm=82, face="+z", x_mm=0, y_mm=0, z_mm=depth / 2, name="Bore")
# Cylinder seat: Ø34 slot with its round end centred in the cylinder plane, open to the front face (so the rods come out
# forward). Top-offset plane: sketch u = X, v = -Z.
add_plane(base="top", offset_mm=case_apothem, name="Seat plane")
add_sketch(plane="Seat plane", name="Seat sketch", start_mm=[-17, 0], segments=[
    {"arc": [17, 0], "through": [0, 17]}, {"line": [17, -31]}, {"line": [-17, -31]}, {"line": [-17, 0]}])
cut_sketch(sketch="Seat sketch", depth_mm=8, name="Cylinder seat")
add_circular_pattern(count=5, center_x_mm=0, center_y_mm=0, feature_name="Cylinder seat")
expect(bodies=1, bbox=((-51.725, 51.725), (-54.387, 44), (-30, 30)))
add_chamfer(distance_mm=0.5, edges={"feature": "Case", "min_length_mm": 55}, name="Edges")
set_material(name="6061 Alloy")
expect(bodies=1)
