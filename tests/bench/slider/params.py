"""Crank-slider on a 600 mm base (mm). Crank axis = Z through the origin, the slider runs along +X."""
import math

INTERFACES = ["shaft_d", "pin_d"]
shaft_d = 8.0          # bore of the 608 bearing
pin_d = 10.0
bearing_d, bearing_w = 22.0, 7.0
crank_r, rod_l = 100.0, 260.0
base_front = -10.0     # the parts' origins lie in the plane z = 0, the crank's front
base_left, base_w, base_h, base_t = -135.0, 600.0, 80.0, 20.0
slot_h = 40.0          # between the rails


def slider_x(angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return crank_r * c + math.sqrt(rod_l ** 2 - (crank_r * s) ** 2)


def link(length, r):
    """add_sketch arguments of a bar with round ends about (0, 0) and (length, 0)."""
    return [0, r], [{"arc": [0, -r], "through": [-r, 0]}, {"line": [length, -r]},
                    {"arc": [length, r], "through": [length + r, 0]}, {"line": [0, r]}]
