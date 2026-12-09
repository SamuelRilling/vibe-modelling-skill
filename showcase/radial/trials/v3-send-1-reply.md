<!-- Trial V3, round 2: reply to the user message "send". Verbatim. Instead of specs, the agent found two conflicts in its own approved values and returned a change turn. Next user message: "send" again. -->

**Nothing has been built yet.** While writing the build spec I found 2 problems in the values you approved. The rules don't let me change an approved value without asking, so I need your OK on these fixes first.

1. **The link rods hit the cylinder bore.** The link rods swing up to ±24.9°. Because the approved rod outline is 10–12 mm wide all along its length, it reaches 13.8 mm from the cylinder axis inside the bore, which is only 11 mm in radius.
2. **The bolt heads overlap the cylinder bodies.** A round flange around the Ø30 barrel or Ø32 head leaves a ring only 3–4 mm wide, but an M3 hex head is 5.5 mm across its flats.

**Proposed changes (only the rows that change)**

| Field | Was | Now | Status |
|---|---|---|---|
| link-rod (×4) | Circles R5 and R6 joined by tangent lines | Eyes Ø10 at the knuckle end and Ø12 at the gudgeon end, joined by a straight 5 mm wide shank, 5.6 thick | Fixed: tightest gap is 1.26 mm to the bore and 3.6 mm to the piston skirt; link rods stay at least 18.8 mm from each other and from the master rod |
| Barrel spigot | Ø26 from y −8 to 0 (bottom 35 mm from the crank axis) | Ø26 from y −5 to 0, ending at the cavity wall (38 mm) | Fixed: the rods swing less at that height, and the gap to the master-rod plates grows from 1 to 4 mm |
| Barrel base flange + bolt heads | Ø38 round, 4× M3 hex on a 30 mm bolt circle | Square 38 × 38, corner radius R4, 4× M3 hex at (±14.5, ±14.5) | Fixed: about 2.3 mm from hex to the core and 1.3 mm to the flange edge |
| Barrel top flange | Ø38 round | Square 38 × 38, R4 | Fixed: so the head bolt heads sit over metal |
| Head flange + bolt heads | Ø38 round, 4× M3 hex on a 30 mm bolt circle | Square 38 × 38, R4, 4× M3 hex at (±14.5, ±14.5) | Fixed: about 1.3 mm from hex to the core and to the flange edge |

- At bottom dead centre the piston skirt now drops 6.6 mm below the spigot instead of 3.6 mm. It still clears the crank webs by 3.4 mm.
- The bounding box stays the same: Ø199.6, X −99.6..99.6, Y −92.9..98, Z −34..56.

**Alternatives**

- **Rods:** keep the 8 mm spigot and use a 4 mm wide link shank instead. That leaves only 0.56 mm to the bore.
- **Bolts:** keep the round flanges, thin the barrel core to Ø26 (2 mm wall) and use M2.5 hex heads on a 32 mm bolt circle. That leaves only 0.5 mm on each side of the heads.

Send now or change anything?
