<!-- Trial V3b, round 2: reply to "send". Prose verbatim. The reply quoted all 11 part specs in code blocks; to avoid a second copy, each part block is replaced here by a pointer to the file the agent wrote (copied unchanged to v3b-specs/; every EXPECT volume in the reply was checked against its file and matches). The condensed assembly block differs from the file and is kept verbatim. Note: this agent also called the SolidWorks MCP's get_status (read-only), following the skill's handoff line "check that the CAD program is running". -->

The build spec for the radial engine is written: 11 part specs and 1 assembly spec, all values as approved. All 12 files pass the skill's format check (`lint_spec.py`), and SolidWorks 2020 (revision 28) is running and answering. Nothing has been modelled yet.

Changes and notes since the proposal:
- **Overall size:** the "about 203 × 193 × 79" I gave you left out the bolt heads. With them it is about 204 × 196 × 82 (X −102.1..102.1, Y −92.7..103, Z −30..52). No design value changed.
- **Explode directions:** the spec format only allows up/down/front/back/left/right or ±X/±Y/±Z. Cylinders 2–5 point at angles, so their explode steps use an "outward k" direction vector, defined once at the top of the EXPLODE block. The builder needs to accept that.
- **Feature names:** pattern copies have no names of their own in SolidWorks. The mates call them "Cylinder seat k", "Tube socket ka/kb", "Knuckle hole k" and "Body flat k", and each part spec says which copy is which.
- **Volumes:** turned-part volumes come from `geometry.py revolve`. The others were computed separately (pappus + shapely). The crankcase and head volumes are good to ±0.3 % because their fillet and chamfer amounts are approximated.

**Build order** (passed on to the builder):
1. Before starting, check that SolidWorks is running and the CAD tool answers. It is answering now.
2. **Stage A:** build the 11 parts one at a time. Check each against its EXPECT line and save it before starting the next.
3. **Stage B:** assemble the moving mechanism: crankcase, crankshaft, master rod, link rods, knuckle pins, pistons and wrist pins (20 components, 41 mates including the driver). Check for interference and check piston 1's position at 0/90/180/270°.
4. **Stage C:** add the cylinders, heads, pushrod tubes and rear cover (22 components, 53 mates). Then set up the explode.

Rules for the builder: never edit the spec; build the nearest equivalent and list each difference. If an interface dimension would have to change, stop and report instead.

I haven't started building, because 42 components and 94 mates is a long job for one run. It needs your go-ahead, or a separate builder session, starting with Stage A.

[code block: `v3b-specs/radial5-crankcase-v1.txt`]
[code block: `v3b-specs/radial5-crankshaft-v1.txt`]
[code block: `v3b-specs/radial5-master-rod-v1.txt`]
[code block: `v3b-specs/radial5-link-rod-v1.txt`]
[code block: `v3b-specs/radial5-knuckle-pin-v1.txt`]
[code block: `v3b-specs/radial5-piston-v1.txt`]
[code block: `v3b-specs/radial5-wrist-pin-v1.txt`]
[code block: `v3b-specs/radial5-cylinder-v1.txt`]
[code block: `v3b-specs/radial5-head-v1.txt`]
[code block: `v3b-specs/radial5-pushrod-tube-v1.txt`]
[code block: `v3b-specs/radial5-rear-cover-v1.txt`]

```
ASSEMBLY: engine v1 · ground case · units mm · file radial5-engine-v1
COMPONENTS:
  case = crankcase v1
  cover = rear-cover v1
  crank = crankshaft v1
  master = master-rod v1
  link2..link5 = link-rod v1 (4 instances: link2, link3, link4, link5)
  kpin2..kpin5 = knuckle-pin v1 (4 instances)
  piston1..piston5 = piston v1 (5 instances)
  wpin1..wpin5 = wrist-pin v1 (5 instances)
  cyl1..cyl5 = cylinder v1 (5 instances)
  head1..head5 = head v1 (5 instances)
  tube1a, tube1b .. tube5a, tube5b = pushrod-tube v1 (10 instances)
MATES:
  crank.Main journal axis concentric case.Nose bore
  crank.top plane coincident case.front plane, normals aligned (crank +Y toward the nose)
  master.Crankpin bore concentric crank.Crankpin axis
  master.front plane coincident case.front plane, normals aligned
  for k = 2..5:
    kpin<k>.Body axis concentric master.Knuckle hole <k>
    kpin<k>.top plane coincident master.front plane
    link<k>.Knuckle bore concentric kpin<k>.Body axis
    link<k>.front plane coincident master.front plane, normals aligned
  for k = 1..5:
    piston<k>.Body axis concentric case.Cylinder seat <k>
    wpin<k>.Body axis concentric piston<k>.Pin bore
    wpin<k>.top plane coincident case.front plane
    (k = 1) master.Small-end bore concentric wpin1.Body axis · (k = 2..5) link<k>.Wrist-pin bore concentric wpin<k>.Body axis
    cyl<k>.Body axis concentric case.Cylinder seat <k>
    cyl<k>.top plane coincident case.Body flat <k>
    cyl<k>.front plane coincident case.front plane, normals aligned
    head<k>.Body axis concentric cyl<k>.Body axis
    head<k>.top plane coincident cyl<k>.top face of Body
    head<k>.front plane coincident case.front plane, normals aligned (Rocker boxes toward +Z)
    for s = a, b: tube<k><s>.Body axis concentric case.Tube socket <k><s> · tube<k><s>.top plane coincident case.bottom face of Tube socket <k><s>
  cover.Body axis concentric case.Cavity
  cover.top plane coincident case.back face of Body
  cover.right plane coincident case.right plane
FREE: crank turns about the crank axis; master, link rods, knuckle pins, wrist pins and pistons follow it; everything else is fixed
DRIVER: angle crank.front plane to case.right plane · 0° = Crankpin toward +Y (cylinder 1 at top dead centre) · positive = clockwise seen from the rear
EXPLODE: +Y = up, +Z = front; outward k = along cylinder k axis: 1 (0, 1, 0) · 2 (−0.951, 0.309, 0) · 3 (−0.588, −0.809, 0) · 4 (0.588, −0.809, 0) · 5 (0.951, 0.309, 0)
  1–5. head1..head5 · outward k · 70
  6–15. tube1a..tube5b · outward k · 35
  16–20. cyl1..cyl5 · outward k · 50
  21. cover · −Z · 120
  22–26. wpin1..wpin5 · +Z · 30
  27–31. piston1..piston5 · outward k · 30
  32–35. link2..link5 · outward k · 20
  36–39. kpin2..kpin5 · −Z · 60
  40. master · −Z · 35
  41. crank · −Z · 90
EXPECT: 42 components · 94 mates · no interference at DRIVER 0/90/180/270° · piston1 origin at (0, 72, 0) / (0, 58.79, 0) / (0, 48, 0) / (0, 58.79, 0)
```

The assembly spec above is condensed with `for k` loops to save space. The assembly file has every component, mate and explode step written out (42 components, 93 mate lines plus the driver = 94 mates, 41 explode steps), and that is the version that passed the format check.

Files are in `<scratchpad>\radial`:
- radial5-crankcase-v1.txt
- radial5-crankshaft-v1.txt
- radial5-master-rod-v1.txt
- radial5-link-rod-v1.txt
- radial5-knuckle-pin-v1.txt
- radial5-piston-v1.txt
- radial5-wrist-pin-v1.txt
- radial5-cylinder-v1.txt
- radial5-head-v1.txt
- radial5-pushrod-tube-v1.txt
- radial5-rear-cover-v1.txt
- radial5-engine-v1.assembly.txt
