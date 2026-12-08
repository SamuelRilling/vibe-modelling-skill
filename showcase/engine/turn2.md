> send
> (then one correction message: shared parameter names, volumes)

All six specs are below, complete and corrected. They replace the earlier set.
- Shared parameters now have one name and one value everywhere they are used.
- Every part has a volume in EXPECT.
- No geometry changed.

The volumes are hand-calculated, the spec lint script was not run, and nothing has been modelled.

**Shared parameters** (repeated in each spec that uses them):

| Name | Value | Used in |
|---|---|---|
| bore_d | 40 | block, piston |
| crank_r | 20 (stroke 40) | block, crankshaft, assembly |
| rod_l | 70 | block, conrod, assembly |
| comp_h | 16 | block, piston, assembly |
| main_d | 12 | block, crankshaft |
| crankpin_d | 10 | crankshaft, conrod |
| wristpin_d | 10 | conrod, wrist-pin, piston |
| rod_t | 8 | block, crankshaft, conrod, piston |
| side_gap | 0.5 | block, crankshaft, piston, assembly |
| web_t | 8 | block, crankshaft |

All parts are modelled as installed. Plane mapping:
- Front plane: sketch x = X, y = Y.
- Top plane: sketch x = X, y = −Z.
- Right plane: sketch x = −Z, y = Y.

```
PART: block v1 · aluminum 6061, machined · units mm · file engine-block-v1
ORIENTATION: up = +Y (cylinder axis); front = +Z (open crank side)
DATUM: origin where crank axis (Z) crosses cylinder axis (Y); symmetric about right plane
PARAMETERS: bore_d=40  crank_r=20  rod_l=70  comp_h=16  main_d=12 (H7)  rod_t=8  side_gap=0.5  web_t=8
  W=60  foot_bot=-40  foot_t=6  foot_zf=25  wall_th=10  wall_top=46  cyl_od=50  cyl_bot=40  bore_bot=30
  wall_zf=-(rod_t/2+side_gap)-web_t-side_gap = -13  wall_zr=wall_zf-wall_th = -23
  cyl_top=crank_r+rod_l+comp_h = 106

1. Foot: extrude · top plane, start offset Y=foot_bot: rectangle x -W/2..W/2, y -25..23 (Z wall_zr..foot_zf) · blind foot_t, +Y
2. Back wall: extrude, merge · front plane, start offset Z=wall_zr: rectangle x -W/2..W/2, y foot_bot..wall_top · blind wall_th, +Z
3. Cylinder: extrude, merge · top plane, start offset Y=cyl_bot: circle Ø cyl_od at (0,0) · blind cyl_top-cyl_bot = 66, +Y
4. Bore: cut · top plane, start offset Y=bore_bot: circle Ø bore_d at (0,0) · blind cyl_top-bore_bot = 76, +Y
5. Main bearing: cut Ø main_d · front plane: center (0,0) · through all, both directions

EXPECT: 1 body · bbox 60 × 146 × 50 (Y -40..106, Z -25..25) · volume ≈ 107 309 mm³ · 5 features
```

```
PART: crankshaft v1 · steel 1045, machined · units mm · file engine-crankshaft-v1
ORIENTATION: as installed at top dead centre; axis along Z, crankpin up
DATUM: origin on main axis at the rod mid-plane
PARAMETERS: crank_r=20  main_d=12 (g6)  crankpin_d=10 (g6)  rod_t=8  side_gap=0.5  web_t=8
  web_d=56  shaft_L=22.5
  web_zf=-(rod_t/2+side_gap) = -4.5  web_zr=web_zf-web_t = -12.5  crankpin_L=rod_t+1.5 = 9.5

1. Web and shaft: revolve 360° about Z · right plane, profile (35,0) (35,6) (12.5,6) (12.5,28) (4.5,28) (4.5,0), closed
   (x = -Z: shaft end -web_zr+shaft_L = 35; y: main_d/2 = 6, web_d/2 = 28)
2. Crankpin: extrude, merge · front plane, start offset Z=web_zf: circle Ø crankpin_d at (0,crank_r) · blind crankpin_L, +Z

EXPECT: 1 body · bbox 56 × 56 × 40 (Z -35..5) · volume ≈ 22 995 mm³ · 2 features
```

```
PART: conrod v1 · aluminum 6061, machined · units mm · file engine-conrod-v1
ORIENTATION: as installed at top dead centre; small end up
DATUM: origin on big-end bore axis at mid-thickness
PARAMETERS: rod_l=70  rod_t=8  crankpin_d=10 (bore H7)  wristpin_d=10 (bore H7)
  shank_w=10  big_od=20  small_od=18

1. Big eye: extrude · front plane: circle Ø big_od at (0,0) · mid-plane rod_t
2. Small eye: extrude · front plane: circle Ø small_od at (0,rod_l) · mid-plane rod_t
3. Shank: extrude, merge all · front plane: rectangle x -shank_w/2..shank_w/2, y 0..rod_l · mid-plane rod_t
4. Big bore: cut Ø crankpin_d · front plane: center (0,0) · through all, both directions
5. Small bore: cut Ø wristpin_d · front plane: center (0,rod_l) · through all, both directions

EXPECT: 1 body · bbox 20 × 89 × 8 (Y -10..79) · volume ≈ 7446 mm³ · 2 holes · 5 features
```

```
PART: wrist-pin v1 · steel 1045, machined · units mm · file engine-wrist-pin-v1
ORIENTATION: as installed; axis along Z
DATUM: origin on axis at mid-length
PARAMETERS: wristpin_d=10 (g6)  wristpin_L=36

1. Pin: extrude · front plane: circle Ø wristpin_d at (0,0) · mid-plane wristpin_L

EXPECT: 1 body · bbox 10 × 10 × 36 · volume ≈ 2827 mm³ · 1 feature
```

```
PART: piston v1 · aluminum 6061, machined · units mm · file engine-piston-v1
ORIENTATION: as installed; crown up, pin axis along Z
DATUM: origin where pin axis crosses piston axis
PARAMETERS: bore_d=40  comp_h=16  wristpin_d=10 (bore H7)  rod_t=8  side_gap=0.5
  piston_clear=0.1  H=32  wall=3  crown=5  boss_d=16
  D=bore_d-2*piston_clear = 39.8  boss_gap=rod_t+2*side_gap = 9

1. Body: revolve 360° about Y · front plane, profile (0,16) (19.9,16) (19.9,-16) (16.9,-16) (16.9,11) (0,11), closed
   (x: D/2 = 19.9, D/2-wall = 16.9; y: comp_h = 16, comp_h-H = -16, comp_h-crown = 11)
2. Front boss: extrude, merge · front plane, start offset Z=+boss_gap/2: circle Ø boss_d at (0,0) · up to inner wall of Body, +Z
3. Rear boss: extrude, merge · front plane, start offset Z=-boss_gap/2: circle Ø boss_d at (0,0) · up to inner wall of Body, -Z
4. Pin bore: cut Ø wristpin_d · front plane: center (0,0) · through all, both directions

EXPECT: 1 body · bbox 39.8 × 32 × 39.8 · volume ≈ 17 981 mm³ · 9 gap between bosses · 4 features
```

```
ASSEMBLY: engine v1 · units mm · file engine-assembly-v1 · ground: block (origin = assembly origin)
COMPONENTS: block v1, crankshaft v1, conrod v1, wrist-pin v1, piston v1
PARAMETERS: crank_r=20  rod_l=70  comp_h=16  side_gap=0.5
START POSITIONS (top dead centre): block (0,0,0) · crankshaft (0,0,0) · conrod (0,crank_r,0) = (0,20,0)
  wrist-pin and piston (0,crank_r+rod_l,0) = (0,90,0)
MATES:
1. crankshaft main axis concentric block.Main bearing
2. crankshaft.Web rear face to block.Back wall front face: distance side_gap
3. conrod.Big bore concentric crankshaft.Crankpin
4. conrod origin point coincident with block front plane
5. wrist-pin axis concentric conrod.Small bore, rotation locked
6. wrist-pin origin point coincident with block front plane
7. piston body axis concentric block.Bore
8. piston.Pin bore concentric wrist-pin axis
9. DRIVER: angle, crankshaft right plane to block right plane, 0° = top dead centre
APPEARANCE: block about 60% transparent
FREE: crank rotation only, set by DRIVER
DRIVER: mate 9
EXPLODE: piston +Y 100 · wrist-pin +Y 100 then +Z 40 · conrod +Z 50 · crankshaft +Z 30
EXPECT: 5 components · 9 mates · no interference at DRIVER 0/90/180/270°
  piston origin height at those angles: 90 / 67.08 / 50 / 67.08
```

Notes for whoever builds it:
- At 180° and 270°, check that the angle mate has not flipped. The piston should keep moving smoothly through a full turn.
- If SolidWorks reports mates 7 and 8 as over-defining, replace mate 7 with a point-on-axis mate: piston origin on the bore axis.
