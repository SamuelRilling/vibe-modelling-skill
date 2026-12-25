# The bought bearing, simplified to its envelope. Axis +Y, origin at mid-width.
add_revolved_profile(profile_mm=[[4, -3.5], [11, -3.5], [11, 3.5], [4, 3.5]], name="Ring")
set_material(name="AISI 304")
expect(bodies=1, bbox=((-11, 11), (-3.5, 3.5), (-11, 11)))
