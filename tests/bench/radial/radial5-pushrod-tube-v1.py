# Pushrod tube: Ø6/Ø4 tube with Ø7.5 end collars, from the cam-housing flat to the rocker-box underside.
# Axis +Y outward; origin on the axis at the lower end face.
from params import deck_r, cam_apothem

length = deck_r + 12 - cam_apothem   # 58: rocker-box underside to cam flat
add_revolved_profile(profile_mm=[[2, 0], [3.75, 0], [3.75, 3], [3, 3], [3, length - 3], [3.75, length - 3],
                                 [3.75, length], [2, length]], name="Tube")
expect(bodies=1, volume=1006.5, bbox=((-3.75, 3.75), (0, 58), (-3.75, 3.75)))
add_chamfer(distance_mm=0.3, edges={"min_length_mm": 22}, name="Edges")
set_material(name="6063-T6")
expect(bodies=1)
