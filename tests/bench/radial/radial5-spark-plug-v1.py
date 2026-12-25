# Spark plug: thread (in the head's plug hole), 10 AF hex, ceramic body, terminal. Axis +Y outward from the seat;
# origin on the axis at the seat (hex bottom face). Top-plane sketch: u = X, v = -Z.
from params import hexagon

add_revolved_profile(profile_mm=[[0, -7], [3.8, -7], [3.8, 0], [3.5, 0], [3.5, 15], [1.5, 15], [1.5, 18], [0, 18]],
                     name="Plug body")
expect(bodies=1, volume=916.0)
add_extruded_profile_on_plane(points_mm=hexagon(0, 0, 10), plane="top", depth_mm=5, name="Hex")
expect(bodies=1, bbox=((-5.774, 5.774), (-7, 18), (-5, 5)))
add_chamfer(distance_mm=0.3, edges=[{"within_mm": [[-2, 17.5, -2], [2, 18.5, 2]]},
                                    {"within_mm": [[-4, -7.5, -4], [4, -6.5, 4]]}], name="Edges")
set_material(name="Plain Carbon Steel")
expect(bodies=1)
