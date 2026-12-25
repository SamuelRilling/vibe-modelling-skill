"""Shared sizes of the hinge (mm). Pin axis = Y through the origin, base leaf to the left, flap to the right, front +Z."""

INTERFACES = ["pin_d", "stem_d"]  # one size, several parts: change it once in the assembly's equations

pin_d = 5.0        # pin; the base holds it, the flap turns on it
stem_d = 4.0       # knob stem; its hole in the flap
play = 0.2         # on the diameter where parts turn or slide in, and between the knuckles

leaf_w = 40.0      # pin axis to the free edge
leaf_h = 60.0
leaf_t = 3.0
knuckle_r = 5.0    # the leaf's back is flush with the knuckle's back
knuckle_h = 20.0   # three rows: base, flap, base
knob_x = 32.0      # pin axis to the knob

back_z = -knuckle_r
front_z = back_z + leaf_t       # the leaf's front face, seat of the knob
edge_x = knuckle_r + 0.5        # where a leaf starts beside the other one's knuckle
screw_d = 4.0
screw_x, screw_y = 22.0, 20.0
