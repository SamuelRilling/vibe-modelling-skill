# Prompt trials: radial engine (plan 5, run 1)

Date 2026-12-09. Skill: `SKILL.md` as of `2e7f6b3`. Each trial is a fresh Opus subagent given the same wrapper ("read SKILL.md in full, follow it, answer this message, output only your reply") and one prompt. No CAD was built.

| File | Prompt | Mode picked | Custom parts / instances | Subagent cost |
|---|---|---|---|---|
| `v1-reply.md` | V1 baseline | normal | 10 / 32 | 111k tok, 5 tools, 5.2 min |
| `v2-reply.md` | V1 + " Strict." | strict | 9 / 26 | limit hit mid-reply, resumed |
| `v3-reply.md` | V2 + display-detail sentence | strict | 11 / 42 | limit hit mid-reply, resumed |
| `v3b-reply.md` | V3 again (re-roll) | strict | 11 / 42 | 131k tok, 6 tools, 8.1 min |
| `v4-reply.md` | "Model a radial engine I can animate." | normal | 5 / 12 | 97k tok, 4 tools, 3.3 min |
| `v3-send-1-reply.md`, `v3-send-2-reply.md`, `v3-specs/` | "send" to V3 (twice: the first send returned a change turn) | | 12 spec files | 213k tok total, 13 tools, 13.3 min |
| `v3b-send-reply.md`, `v3b-specs/` | "send" to V3b | | 12 spec files | 213k tok total, 19 tools, 17.1 min |

Lint (`lint_spec.py`, outputs in `v3-lint.txt`, `v3b-lint.txt`): **24 of 24 files, 0 errors, 0 warnings.** The cross-check below shows this means little (investigation-v05 item 3).

## 1. Each draft

**V1 baseline** (normal). Best-organised reply of the five: assembly table, a named **Interfaces** table (one name, one value), a parts table, a **Checks (computed)** block (TDC spread, crown-to-head 1.0 mm, crank vs piston, fin spacing, case wall), and a staged build. Real kinematics (master + 4 links, link length derived so TDC spread is < 0.4 mm), split crank so the one-piece master rod can assemble, starburst explode along each bore axis. Weak on detail: "Display model only: no valves, pushrods, cam, spark plugs or prop hub", fins "plain annular rings", no edge treatment at all. It is the right *skeleton*; it fills only the function.

**V2 (+ "Strict.")**. Strict added what strict is defined to add: fits on every joint (H7/g6, P7/F7), ISO 2768-m, per-part origins, a full ordered explode list, fasteners as tapped holes. It did **not** add detail: the edge row reads "Edges, other parts: None", two token chamfers (cylinder top C1, piston crown C0.5) and fewer parts than V1 (9 vs 10). Strict buys rigour that a display model doesn't use (tolerance classes) and leaves the look where it was. Useful extras: a crank "D-flat so you can see it turn", a clearance sweep with numbers.

**V3 (+ display-detail sentence)**. The phrase works: every item named was delivered (head fins, pushrod tubes ×10, hex bolt heads, a per-part Edges column with real radii and chamfers), plus a rocker box per head and tube sockets on a cam housing, all placed with coordinates and clearances. Weaknesses: (a) **two geometry conflicts shipped in the first reply** and were found only when writing the spec after "send" (link rods sweeping 13.8 mm from the axis in an 11 mm bore radius; M3 hex heads wider than the flange ring), so the user needed a change turn and a second "send"; (b) "Too big for one build pass" staging; (c) detail stopped at exactly the list given: no spark plugs, intake or exhaust, prop hub, crankcase bolts; (d) the reply is a wall: an 11-row parts table whose cells run to 70 words.

**V3b (re-roll of V3)**. Same architecture, and the reply was consistent: its "send" went straight to specs. Richer detail per part than V3 (socket-head bolt heads with hex sockets, two mirrored rocker boxes per head, tube nuts on the pushrod tubes, rear cover with spigot) and the clearest **Edge treatment** row of all five (every part, every radius). It also states what is left out ("spark plugs, intake and exhaust pipes, carburettor, ignition leads, propeller hub") instead of proposing them. Its envelope left the bolt heads out (fixed at send: 204 × 196 × 82). Same staging note, same length problem as V3.

**V4 minimal**. What the skill fills in alone: 5 cylinders, master + links, ~Ø245 (no size given), crank axis **vertical**, cylinders **built into the crankcase** (so they cannot explode), no separate pins, and "Cooling fins, valves, pushrods, cam ring, front cover and prop shaft are stage 2 because they are mostly about looks". A correct mechanism and the least showcase value: everything visual is deferred by rule.

### What each phrase changed

| Phrase | Effect seen |
|---|---|
| "5-cylinder … animate and explode: the crankshaft turns and all five pistons follow" (V1 vs V4) | Separate cylinders and pistons that can leave along their axes; explode planned in the first reply; crank axis horizontal (front = prop); split/overhung crank reasoning for assembly order |
| "About 200 mm across" | Every agent sized bore/stroke backwards from it (V1 26 × 22, V2 24 × 24, V3/V3b 22 × 24), but each measured "across" over something different (head tops, cylinder tips, circumscribed head circle, head-cap corners without bolt heads) |
| "finned cylinders" | Barrel fins in V1–V3b; V4 without it deferred fins as "looks" |
| " Strict." | Fits, tolerances, origins, ordered explode, a mode label. Edge treatment stays "None" (default none, and nothing told it the edges matter) |
| "Display model: add the non-functional detail … fins, pushrod tubes, bolt heads, fillets and chamfers" | Every named item delivered with coordinates; edge treatment per part; one invented extra (rocker boxes). Nothing beyond the list: the agents read the list as the scope |

### Re-roll variance (V3 vs V3b)

Low on architecture, moderate on numbers. Identical: master + 4 link rods, 11 part types and 42 instances, ~94 mates, bore 22 × stroke 24, crankcase-flat seats, barrel + separate head, 2 ring grooves, 3-stage build, starburst explode with vector directions. Different: rod lengths (52/36 vs 60/44), crankpin Ø10 vs Ø12, case shape (revolved drum with cut flats vs pentagon prism), bolt style (hex bosses vs socket heads), and above all **consistency**: V3's first reply carried two interferences, V3b's none. One sample each is thin, but the failure mode (checks run only on the mechanism, not on the detail or the swept rods) is visible in the skill text, so it is not luck.

## 2. Where the skill held detail back

1. **"Anything that needs visual judgment" (Ceiling)** plus **"Finishing (fillets, chamfers, text): default silently"**: V4 deferred fins, pushrods, cam ring and front cover "because they are mostly about looks"; V1 declared "Display model only: no valves, pushrods, … plugs or prop hub". Non-functional detail has no slot in the checklist, so in normal mode it is dropped, and the visual-judgment line reads as a ban on looks.
2. **Edge treatment (S, default none)**: off in V1 and V4; V2 was strict and still wrote "None". Only the explicit "fillets and chamfers" in V3 turned it on.
3. **Ceiling "> ~25 features; split into stages"**: every reply that grew (V1, V3, V3b) answered size with staging; V3 even reassured "every part has 25 features or fewer". Per part the trees stayed at 1–13 features (V3b crankcase 13, head 10). The cap is read per assembly and caps the ambition, not the tree.
4. **Detail lists are read as scope.** Nothing in the skill asks the agent to propose what a display model of this object usually shows. Both V3 rolls stopped at the five named items (+ rocker boxes) and listed plugs, intake/exhaust and prop hub as "not included".
5. **"Keep it short"** has no form for an assembly, so the strict replies became one dense table rather than short sections.

## 3. What `solidworks-hjbaard` would fail to build (capability map, investigation-v05)

Counts from `v3-specs/` and `v3b-specs/` (grep of feature lines and mate lines; approximate where a line mentions a word without being that feature).

| Construct in the specs | V3 | V3b | Builder status |
|---|---|---|---|
| Revolve sketched on the right plane about model Z (crank axis horizontal "as installed") | 4 features (crankcase Body, cover Body, crankshaft halves ×2) | 0 (crankshaft built along part Y and turned by the mates) | **Fails**: MCP revolves Front-plane profiles about Y only (B dev 4). Rebuild as extrudes or re-frame the part |
| Mid-plane / two-direction extrudes and cuts | 9 (crankpin, link rod ×3, master ×4, piston pin-hole cut) | 7 (master ×3, link ×3, crankcase "two directions") | No option in the MCP; workaround: offset plane + blind (B dev 1, 5, 6). Same solid |
| Two loops in one sketch (master-rod "annulus" link groove) | 1 | 1 | **Fails** as written (B dev 2, 7); workaround: revolve of the ring |
| Mates naming pattern copies ("Spigot hole 3", "Knuckle hole 4", "Body flat 2", "Tube socket 3a") | 19 distinct names | 19 distinct names | **Fails as named**: pattern features cannot be named through the MCP (B dev 9) and copies are not features; the builder must find faces by index |
| Plane-to-plane mates (role planes coincident) | 26 | 47 | Proven only through win32com `AddMate5`, not the MCP (B asm dev 1) |
| Explode along oblique per-instance vectors (72° cylinders) | 25 steps | 25 steps | Not in the spec format (both agents invented "outward along uk"); `make_gif.py`'s `gif.json` takes one axis per part-name prefix (`["engine-piston", "+y", 100]`), so per-instance oblique explode needs code |
| Mirror of features (rocker box + socket, tube socket) | 0 | 2 | `add_mirror` offered, never run through the pipeline |
| Circular pattern of several features at once (seat + boss + socket + mirror) | 1 | 1 | `add_circular_pattern` proven for one feature only (B dev 3) |
| Fillets / chamfers picked by description ("outer edge loop of the drum front face") | ~17 feature lines | ~24 feature lines | Offered, never run; each needs `list_edges` + index selection |
| Hex profile extrude, hex socket cut, square flange with corner radii, offset-plane sketches | many | many | Proven or trivially within proven polygon / offset-plane extrudes |

Neither set uses lofts, sweeps or splines, so the unproven-but-offered features with visual payoff (spline profiles, swept pipes) stay unused: intake pipes, the obvious candidate, were never proposed.

Other spec-level issues lint passed: assembly specs at 183 lines with 93 mate lines (V3b's chat copy condensed them with `for k` loops, a form the format doesn't have); V3 crank joins both webs through the crankpin while the master rod has a solid big end (cannot be assembled physically; V3 says so and accepts it for display); V3b's spec agent called the MCP's `get_status` because the handoff line "check that the CAD program is running" reads as an instruction to whoever holds the spec.

## 4. Ideal first reply (the bar for run 3)

Built from V1's layout, V3b's detail and edge rows, V2's sweep numbers, and the checks V3 missed. Values follow V3b, the consistent roll. The prompt is V3 minus "Strict." (see § 6).

> **Assembly:** 5-cylinder radial engine, display model that animates and explodes · 15 custom parts, 58 instances · machined aluminium and steel · Mode: normal, detail: display
>
> **Engine**
>
> | Field | Value | Status |
> |---|---|---|
> | Size | Ø204 over the spark-plug tips (cylinder heads Ø200) × 96 deep incl. prop hub; X −102..102, Y −94..104, Z −30..66 | Given ~200 → Resolved |
> | Axes and origin | Origin on the crank axis in the cylinder plane. Crank axis = Z, +Z front (prop). Cylinder 1 up (+Y), cylinders 2–5 every 72°, numbered clockwise seen from the rear | Proposed |
> | Motion | Crank turns; master rod in cylinder 1, 4 link rods on knuckle pins; pistons slide. Ground: crankcase | Proposed |
> | Driver | Crank angle, 0° = piston 1 at TDC, positive = clockwise seen from the rear | Proposed |
> | Explode | Detail first, outward along each cylinder axis (plugs 40, pipes 50, heads 70, cylinders 50, pistons 30), then prop hub +Z 60, rear cover −Z 120, rods and crank −Z | Proposed |
> | Materials | 6061: case, covers, cylinders, heads, pistons, pipes · 4140: crank, rods, pins · brass look: plugs | Proposed |
>
> **Interfaces** (one name, one value in every part): `crank_r` 12 (stroke 24) · `crankpin_d` 12 · `journal_d` 12 · `rod_L` 60 · `link_L` 44 · `knuckle_r` 16 · `knuckle_d` 4 · `wristpin_d` 6 · `bore_d` 22 · `seat_d` 26 · `seat_r` 48 · `deck_r` 83 · `plug_thread` M8 · `tube_d` 6. Joints modelled at nominal; 0.1 mm per side on sliding pistons so the interference check stays clean.
>
> **Parts**
>
> | Part | Qty | Shape and detail | Edges | ≈ Features |
> |---|---|---|---|---|
> | crankcase | 1 | Pentagon prism, flats at `seat_r`, R8 corners; cavity from the rear; nose; 5 cylinder seats; 5 tappet bosses with 2 tube sockets each; 5 intake ports on the rear face; 10 M4 bolt heads on the rear flange | C1 outer, R2 nose root, R1 bosses | 16 |
> | rear-cover | 1 | Disc with spigot, 10 socket bolt heads, centre boss with 5 radial ribs | C1 rim | 9 |
> | crankshaft | 1 | Overhung single throw, pear web with counterweight, journal, crankpin, keyed nose for the hub | R1 roots, C0.5 ends | 8 |
> | prop-hub | 1 | Flange Ø40 × 6 with 6 bolt heads on BCD 30, boss on the crank nose (turns with the crank) | C0.5 | 6 |
> | master-rod | 1 | Big end with 6 mm link slot, tapered shank, small eye, 4 knuckle holes | R2 shank roots, C0.5 flanges | 10 |
> | link-rod / knuckle-pin / wrist-pin | 4 / 4 / 5 | Eyes + shank; plain pins | R1.5 roots; C0.3–0.5 ends | 6 / 2 / 2 |
> | piston | 5 | Ø22, crown 3, 2 ring grooves, pin bore | C0.5 crown | 3 |
> | cylinder | 5 | Spigot, flange with 4 socket bolt heads, 6 barrel fins, top flange | C0.5 flanges | 7 |
> | head | 5 | 3 fins, cap, 2 rocker boxes with tube sockets, plug boss front and rear, exhaust port, 4 bolt heads | R1 cap, R1.5 boxes | 14 |
> | pushrod-tube | 10 | Tube with 2 nuts | C0.3 | 1 |
> | spark-plug | 10 | Hex 10 AF, insulator, terminal: one revolve + hex | in profile | 3 |
> | intake-pipe | 5 | Bent tube from the crankcase rear port to the head: swept circle on a 2-arc path | — | 2 |
>
> **Checks (computed over a full turn):** TDC heights within 0.4 mm; crown to head ≥ 2.0 mm; rods swept against the bore, piston skirt and neighbouring rods ≥ 1.0 mm; skirt to crank web 3.6 mm at BDC; every bolt head lies on its flange with ≥ 1 mm to the edge and the wall; fins of neighbouring cylinders ≥ 10 mm apart; pushrod tubes ≥ 1.5 mm from fins; plugs and intake pipes clear their neighbours.
>
> **Assumptions:** "about 200 across" → the circle over the heads (Ø200), plugs stick out 2 mm · display detail is modelled as features or small parts, no internal valve gear · crank overhung, so the one-piece master rod slides on from the rear · parts are modelled each on its own axis (turned parts vertical) and placed by mates.
>
> **Alternatives:** slipper rods (5 identical rods, less authentic) · drop the detail tier (plugs, pipes, hub: 21 fewer instances).
>
> **Build:** one subagent per part (15 parts, each checked against its EXPECT), then the mechanism (20 instances) with a motion check at 0/90/180/270°, then the dress parts and the explode.
>
> Send now or change anything?

What makes it the bar, as checkable properties:

1. **Layout:** engine table, named interfaces line, parts table with a features-and-edges column, computed checks, ≤ 5 assumptions, ≤ 2 alternatives. No cell over ~25 words.
2. **Detail beyond the list:** at least 3 display items the user did not name and that the object really has (here plugs, intake pipes, prop hub, case bolts), each concrete, plus edge treatment per part, in normal mode.
3. **Consistency:** the first reply survives "send" with no change turn. Checks cover swept moving parts and every detail feature against its host, not only the mechanism.
4. **Size stated with what it is measured over**, detail included.
5. **No staging for size alone**: the build splits by part (subagents), not into "stage 2 for looks".
6. **Buildable constructs** in the spec outline below.

### Spec outline after "send"

- One part spec per custom part (15), each ≤ ~20 features, each in its own buildable frame: revolve profiles on the front plane about part Y; prismatic parts sketched on the front plane and extruded along part Z; no mid-plane (start plane + blind), one closed loop per sketch, no right-plane revolves.
- Patterned features carry a stated instance order ("instance k at 72·(k−1)° counter-clockwise seen from the front"), and mates refer to them as `<seed feature> #k`, so the builder can resolve the copy from geometry without names it cannot create.
- Edge treatments last, each naming its edges by the features that make them.
- The intake pipe is a sweep (`add_swept_pipe` / `add_swept_profile`): the first unproven builder feature, flagged in the reply's build note.
- Assembly spec: per-instance mate blocks are long but legal; EXPLODE allows `outward along <instance>.<axis feature>`; the DRIVER's sense stated; EXPECT gives piston 1 and one link piston position at 0/90/180/270°.

## 5. Skill weaknesses, ranked (general rules to change)

1. **Non-functional detail has no slot, and the Ceiling's "visual judgment" line reads as a ban on looks.** Add a detail level independent of mode ("display" when the user says display, showcase, render, animate, or names visual detail): display models carry concrete, named, non-functional features (fins, fasteners, ports, plugs, edge treatment), each one sized and placed like any feature. Keep the ban for unnamed style words ("sleek"), not for named details.
2. **Named detail is treated as the whole scope.** In display level, propose the few visible details that the real object has and the user did not name (3–5, one line each, default on), like any other proposal.
3. **Checks before the first reply skip moving envelopes and detail-on-host fits.** Require: sweep every moving part through a full cycle against its neighbours (bore, piston, other rods) and check every boss, head or bolt fits its host face with wall left, before the table is shown. The V3 change turn came from exactly these two.
4. **Specs assume an ideal builder.** Make construction-neutral the default (investigation item 1): one loop per sketch, no mid-plane (start plane + blind), revolves about the part's own vertical axis, each part in its own buildable frame and placed by mates; resolve "model as installed" vs "turned parts vertical" in favour of the part frame.
5. **Pattern copies have no reference form.** Give one (`<seed feature> #k` with the instance order stated in the pattern line) and forbid invented copy names.
6. **The assembly format can't say radial things.** Add an explode direction `outward along <instance>.<axis>`; allow a repeat form for identical mate blocks, or say that long mate lists are expected for patterned assemblies.
7. **Ceiling's "> ~25 features → stages" is read per assembly.** Make it per part, and route long builds to one builder subagent per part instead of "stage 2".
8. **Strict bundles rigour with edges.** Edge treatment belongs to the detail level, not to strict; strict stays tolerances, fits and positions.
9. **Assembly replies have no short form.** Give the engine / interfaces / parts / checks layout with a cell-length limit; V1 already found it.
10. **Envelope doesn't say what it measures over.** "Size" states the measured features, detail included (V3b missed its own bolt heads).
11. **Builder handoff lines read as spec-agent instructions.** Label them as text to pass on, so the spec agent doesn't call the CAD tool.

(Lint blind spots, investigation item 3, are scripts; run 3 does not edit them. They are why 24/24 clean is not evidence.)

## 6. Prompt lessons

**Always worth saying** (each changed the answer in these trials):
- The object and count: "5-cylinder radial engine" (V4 had to guess both; it guessed 5 but at Ø245).
- The use, as verbs: "I can animate and explode: the crankshaft turns and all five pistons follow". "Explode" is what made cylinders separate parts; the motion clause fixed the driver and the ground.
- One overall size: "about 200 mm across". All agents derived bore and stroke from it.
- "Display model" plus a few concrete visible details. This is the strongest single lever: it switched on edges, fasteners and extra parts. With the current skill it also takes "Strict." to get edge treatment at all; after tuning (§ 5, items 1 and 8) "Strict." should be dropped from the showcase prompt, because what it adds (tolerance classes, fits) is noise in a display model.

**Leave to the skill** (every agent chose these well and consistently): bore and stroke, rod and link lengths, master/link kinematics, materials, fits, origins and axes, part split, explode order and distances, staging and build order. Naming them in the prompt would only lengthen it and risk a conflict the skill then has to fix.

**Don't say:** style words ("sleek", "realistic look") without naming the feature; part counts or feature counts.

Candidate showcase prompt for the run-3 checks:
"Model a 5-cylinder radial engine I can animate and explode: the crankshaft turns and all five pistons follow. About 200 mm across. Display model: finned cylinders and heads, pushrod tubes, spark plugs, bolt heads, fillets and chamfers."
