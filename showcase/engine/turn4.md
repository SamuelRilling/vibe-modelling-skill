> send

Here are the new flywheel spec and the updated block and assembly specs, with full round fins (the default). The crankshaft, conrod, wrist-pin and piston v1 specs are unchanged and still apply.

Volumes are hand-calculated, the spec lint script was not run, and nothing has been modelled here.

```
DELTA: engine v1 → v2
CHANGED: block gains cooling fins (block v1 → v2) · flywheel added (new part)
AFFECTED: block 6. Fin, 7. Fin pattern (add; features 1-5 unchanged) · assembly: 1 component and mates 10-11 added
UNCHANGED: crankshaft v1, conrod v1, wrist-pin v1, piston v1
```

```
PART: block v2 · aluminum 6061, machined · units mm · file engine-block-v2
ORIENTATION: up = +Y (cylinder axis); front = +Z (open crank side)
DATUM: origin where crank axis (Z) crosses cylinder axis (Y); symmetric about right plane
PARAMETERS: bore_d=40  crank_r=20  rod_l=70  comp_h=16  main_d=12 (H7)  rod_t=8  side_gap=0.5  web_t=8
  W=60  foot_bot=-40  foot_t=6  foot_zf=25  wall_th=10  wall_top=46  cyl_od=50  cyl_bot=40  bore_bot=30
  wall_zf=-(rod_t/2+side_gap)-web_t-side_gap = -13  wall_zr=wall_zf-wall_th = -23
  cyl_top=crank_r+rod_l+comp_h = 106
  fin_od=70  fin_t=2  fin_pitch=8  fin_n=7  fin_y0=52

1. Foot: extrude · top plane (sketch x = X, y = -Z), start offset Y=foot_bot: rectangle x -W/2..W/2, y -25..23 (Z wall_zr..foot_zf) · blind foot_t, +Y
2. Back wall: extrude, merge · front plane (sketch x = X, y = Y), start offset Z=wall_zr: rectangle x -W/2..W/2, y foot_bot..wall_top · blind wall_th, +Z
3. Cylinder: extrude, merge · top plane, start offset Y=cyl_bot: circle Ø cyl_od at (0,0) · blind cyl_top-cyl_bot = 66, +Y
4. Bore: cut · top plane, start offset Y=bore_bot: circle Ø bore_d at (0,0) · blind cyl_top-bore_bot = 76, +Y
5. Main bearing: cut Ø main_d · front plane: center (0,0) · through all, both directions
6. Fin: extrude, merge · top plane, start offset Y=fin_y0: ring between circles Ø fin_od and Ø bore_d at (0,0) · blind fin_t, +Y
7. Fin pattern: linear pattern of Fin · direction +Y · spacing fin_pitch, fin_n instances including the first (fin bottoms at 52, 60, 68, 76, 84, 92, 100)

EXPECT: 1 body · bbox 70 × 146 × 70 (Y -40..106, Z -35..35) · volume ≈ 133 698 mm³ · 7 fins · 7 features
```

```
PART: flywheel v1 · steel 1045, machined · units mm · file engine-flywheel-v1
ORIENTATION: as installed; axis along Z, behind the block
DATUM: origin on axis at the front face (the face toward the block)
PARAMETERS: main_d=12 (bore H7)  wall_zr=-23  fly_gap=1
  fly_d=70  fly_t=10  hole_d=16  hole_bcd=44  hole_n=4

1. Disc: extrude · front plane (sketch x = X, y = Y): circle Ø fly_d at (0,0) · blind fly_t, -Z
2. Shaft bore: cut Ø main_d · front plane: center (0,0) · through all, -Z
3. Spoke holes: cut Ø hole_d · front plane: hole_n × on Ø hole_bcd, centers (22,0) (0,22) (-22,0) (0,-22) · through all, -Z

EXPECT: 1 body · bbox 70 × 70 × 10 (Z -10..0) · volume ≈ 29 311 mm³ · 5 holes (1 bore + 4) · 3 features
```

```
ASSEMBLY: engine v2 · units mm · file engine-assembly-v2 · ground: block (origin = assembly origin)
COMPONENTS: block v2, crankshaft v1, conrod v1, wrist-pin v1, piston v1, flywheel v1
PARAMETERS: crank_r=20  rod_l=70  comp_h=16  side_gap=0.5  wall_zr=-23  fly_gap=1
START POSITIONS (top dead centre): block (0,0,0) · crankshaft (0,0,0) · conrod (0,crank_r,0) = (0,20,0)
  wrist-pin and piston (0,crank_r+rod_l,0) = (0,90,0) · flywheel (0,0,wall_zr-fly_gap) = (0,0,-24)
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
10. flywheel.Shaft bore concentric crankshaft main axis, rotation locked
11. flywheel.Disc front face to block.Back wall rear face: distance fly_gap, flywheel behind the wall
APPEARANCE: block about 60% transparent
FREE: crank rotation only (flywheel turns with it), set by DRIVER
DRIVER: mate 9
EXPLODE: piston +Y 100 · wrist-pin +Y 100 then +Z 40 · conrod +Z 50 · crankshaft +Z 30 · flywheel -Z 40
EXPECT: 6 components · 11 mates · no interference at DRIVER 0/90/180/270°
  piston origin height at those angles: 90 / 67.08 / 50 / 67.08
```

Notes for whoever builds it:
- At 180° and 270°, check that the angle mate has not flipped. The piston should keep moving smoothly through a full turn.
- If SolidWorks reports mates 7 and 8 as over-defining, replace mate 7 with a point-on-axis mate: piston origin on the bore axis.
- If v1 is already built, add features 6 and 7 to the block, then add the flywheel and mates 10 and 11. Nothing needs rebuilding.

> (correction message: delta spec fails lint, missing EXPECT line)

Here is the corrected delta spec, with the EXPECT line added. I could not run `lint_spec.py` here, so please re-run it.

```
DELTA: engine v1 → v2
CHANGED: cooling fins none → 7 (fin_od=70, fin_t=2, fin_pitch=8, fin_y0=52) · flywheel none → 1 (flywheel v1) · components 5 → 6 · mates 9 → 11
AFFECTED: block 6. Fin (edit: add feature) · block 7. Fin pattern (edit: add feature) · flywheel v1 (new part, build from its spec) · assembly mates 10 and 11 (edit: add)
EXPECT: block bbox 70 × 146 × 70 · block volume ≈ 133 698 mm³ · block 7 features · flywheel bbox 70 × 70 × 10 · flywheel volume ≈ 29 311 mm³ · 6 components · 11 mates · no interference at DRIVER 0/90/180/270°
```

The crankshaft, conrod, wrist-pin and piston are unchanged. The block, flywheel and assembly specs from my last message are also unchanged.
