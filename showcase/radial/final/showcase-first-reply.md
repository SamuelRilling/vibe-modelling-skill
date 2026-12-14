Showcase run (plan-6 run 2), first reply. Skill 0.6.3 from the plugin cache, empty non-git folder `Showcase Test\`, session per plan-6, prompt without pins. 2026-12-14.

---

Running numerical sweep checks on the crank/rod geometry before writing the proposal.

**Assembly:** 5-cylinder radial engine, master-and-articulated rods · display detail · machined/turned · Mode: normal

| Field | Value | Status |
|---|---|---|
| Size | Ø200 over head tops (Ø205 over head bolts); 212 mm long from the rear cover to the prop-hub tip | Given → Resolved |
| Axes, origin | Origin on the crank axis in the cylinder plane. The crank axis is model +Y (front/prop up, by the revolve convention); cylinders lie in the XZ plane, cylinder 1 points +Z, then 72° steps counter-clockwise seen from the front | Proposed |
| Ground, motion | Crankcase fixed. The crank turns; the master rod drives piston 1; 4 link rods on knuckle pins drive pistons 2–5 | Proposed |
| Driver | Crank angle to case. 0° = crankpin toward cylinder 1 (top dead centre). Positive = counter-clockwise seen from the front | Proposed |
| Explode | 11 steps: plugs → heads → pushrod tubes → cylinders → rear cover → wrist pins → knuckle pins → pistons → link rods → master rod → crank. Each part moves along its own axis or radially out along its cylinder | Proposed |
| Materials | Case, cover, cylinders, heads, pistons: Al 6061 · crank, rods, pins: steel 4140 · tubes: brass · plugs: steel | Proposed |
| Render | `radial5-engine-v1.gif` · 720 × 720 px · isometric · 720° turn in 72 frames · 8 frames per explode step · 1 s hold · 60 ms per frame (≈250 frames, ≈15 s) | Proposed |
| Colours | Case + cover blue-grey, 50% see-through · cylinders dark grey, 55% see-through, so the pistons show · pistons orange · master rod dark green · link rods light green · crank gold · pins red/violet · heads aluminium · tubes brass · plugs ivory | Proposed |

**Interfaces:** `crank_throw 12` (stroke 24) · `crankpin_d 14` · `main_journal_d 15` · `rod_cc 56` · `knuckle_r 22` · `knuckle_pin_d 6` · `link_cc 34` · `wrist_pin_d 8` · `cyl_bore_d 28` · `piston_d 27.8` · `pad_r 46` · `spigot_d 34` · `deck_r 81` · `tube_d 7` (tube axes at lateral ±9, 30 behind the cylinder plane) · `plug_thread M10×1` (Ø9)

| Part | Qty | Shape and detail | Edges | ≈ feat |
|---|---|---|---|---|
| crankcase | 1 | Pentagon body (apothem 45, corner radius 10, 63 deep), nose Ø30 with Ø15 bore, Ø84 cavity open at the rear, 5 × Ø50 pads with Ø34 spigot holes, 10 tappet bosses for the tubes | R10 corners, nose chamfer 1 | 14 |
| rear-cover | 1 | Pentagon plate 5 thick, Ø30 magneto boss, 5 M3 bolt heads at the corners | Boss chamfer 1 | 5 |
| crankshaft | 1 | Ø15 shaft, counterweight web R28, overhung Ø14 crankpin, Ø36 prop-hub flange with 6 M3 bolt heads, Ø10 nose stub | Pin chamfer 0.5 | 6 |
| master-rod | 1 | Hub plus tapered shank, two Ø56 knuckle flanges with 4 × Ø6 holes on R22, Ø8 small eye; 16 thick at the hub, 8 at the shank | Bore chamfer 0.5 | 9 |
| link-rod | 4 | Tapered rod, 34 centre to centre, Ø6 and Ø8 eyes, 8 thick | Eye chamfer 0.5 | 4 |
| knuckle-pin / wrist-pin | 4 / 5 | Ø6 × 16 solid pin / Ø8 × 24 hollow pin (Ø4 bore) | Chamfer 0.5 (in profile) | 1 |
| piston | 5 | Ø27.8 × 24, crown 3 thick, 2 ring grooves, pin bosses, Ø8 pin hole | Crown chamfer 0.5 | 6 |
| cylinder | 5 | 46 × 46 square base flange, Ø34 barrel, 6 fins Ø48 × 1.5, Ø28 bore, 4 M4 nut heads on the flange | Flange corners R3 | 6 |
| head | 5 | Ø40 core with 4 fins Ø56, front plug boss, 2 rocker boxes with pushrod sockets, 4 M3 bolt heads on top | Top chamfer 1 | 11 |
| spark-plug | 5 | M10 plug: hex 12 across flats, insulator, terminal | Chamfer 0.5 | 3 |
| pushrod-tube | 10 | Ø7/Ø5 brass tube, 40 long | none | 1 |

47 components · 104 mates · 12 part specs + 1 assembly spec

**Checks (computed, full turn in 1° steps):**
- Piston crown travel: 55.2 to 80.0 mm from the crank axis, deck at 81 → 1.0 mm head clearance.
- Clearances:
  - Piston skirt to counterweight: ≥ 3.2 mm.
  - Skirt to master flange: ≥ 11.5 mm.
  - Master rod to link rods: ≥ 7.5 mm.
  - Link rods to each other: ≥ 13.8 mm.
  - Master-flange sweep (R40) inside the R42 cavity.
- Rod angles: master rod up to 12.4°, link rods up to 28.2°.
  - Link shank stays ≥ 2.7 mm inside the piston skirt and ≥ 2.7 mm inside the Ø34 spigot hole.
- Pushrod tubes clear the cylinder fins by 3.5 mm and the flange by 3.5 mm.
- Adjacent cylinder flanges reach 26.6° of the 36° half-pitch.
- Exploded state: every part clears its neighbours, except two moves that pass through the see-through case wall on the way out:
  - The master-rod shank (it sits in cylinder 1's spigot hole).
  - The crank web (it can't leave through the Ø15 nose bore).

**Details I added (on by default):**
1. Rocker boxes on each head.
2. Prop-hub flange with 6 bolt heads.
3. Rear cover with a bolt ring and magneto boss.
4. Tappet bosses where the pushrod tubes enter the case.
5. Square cylinder flanges held down by nut heads.

**Assumptions:**
- "200 across" means the diameter over the head tops. Plugs point forward, parallel to the crank, so they don't add to it.
- A real master rod with articulated link rods, not 5 rods on one pin. Pistons 2–5 run a slightly different stroke from piston 1, as on real radials.
- The engine is modelled nose-up (crank along model Y), so the isometric GIF shows it lying flat, seen from above the front.
- The crank is one piece with an overhung crankpin, and the case is open at the rear under a bolted cover. That lets the master rod and crank come out the back in the explode.
- Fin and port detail is display-only: no valves, cam ring or combustion chamber.

**Alternatives:**
- A — Compact (cylinder, head, plug and tubes as one part): 27 components, about 55 mates. Faster to build, but the explode is plainer.
- B — Add a display stand as the ground part so the crank axis sits horizontal in the GIF. Adds 1 part, and the crankcase then also explodes off the stand.

Default: neither.

**Build:** each part in its own subagent, then the assembly against its EXPECT, then `make_gif.py` writes the GIF to `Showcase Test\`.

Send now or change anything?
