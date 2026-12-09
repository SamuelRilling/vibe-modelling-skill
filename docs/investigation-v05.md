# Investigation: what v0.5 needs beyond one-line rules

Date: 2026-12-09. Read-only review of `SKILL.md` v0.5, `docs/build-spec.md`, `lint_spec.py`, `geometry.py`, the engine showcase (`showcase/engine/`) and test run 3. Every lint result below was run on the committed specs in this session. Size: S < half a day, M ≈ a day, L = several days or a design question.

Ranked by how much a user loses today.

## 1. The skill writes specs for an ideal builder; the real one can't build them as written (M)

- **Evidence.** 15 deviations in the two CAD builds, all "MCP limits, not spec errors": `showcase/engine/build-notes.md` deviations 1–9 and assembly deviation 1; `docs/test-run-3.md` § Deviations 1–3. They come back to four constructs the specs use and `solidworks-hjbaard` can't do: a revolve whose axis is off the Front plane (build-notes 4, test-run-3 3), mid-plane / both-directions extrudes and cuts (build-notes 1, 5, 6, 8), more than one loop per sketch (build-notes 2, 3, 7), and plane/point mates (build-notes asm 1: done through win32com, outside the MCP).
- **Rules conflict.** `SKILL.md:161` (turned parts: one revolve, added for test-run-2 finding 7) plus `SKILL.md:171` (model as installed) put the axis of a crank or pin along Z, revolved on the Right plane; the MCP revolves only Front-plane profiles (guide § 1), so both builds extruded instead. `SKILL.md:173` and `docs/conventions.md:26` (turned parts stand on their axis) contradict "as installed" for any horizontal shaft, and the agents picked "as installed" both times.
- **Impact.** Builders spend turns working around specs (the parts run took 114 turns against a 40-turn budget, `METHOD.md` § What went wrong), two parts fail their EXPECT feature count (item 2), and every deviation is a place where intent can silently drift.
- **Proposal.** A short builder profile: what the target builder can do (revolve plane/axis, loops per sketch, end conditions, mate types), shipped as a doc the skill reads when it knows the builder, and a "construction-neutral" default when it doesn't (revolve "about the part axis" without naming the sketch plane; mid-plane written as an offset start plus blind depth; one loop per sketch). Resolve the orientation conflict in one rule: turned parts keep the installed orientation; the revolve plane is the builder's choice.

## 2. EXPECT feature counts depend on the builder, so correct parts fail (S)

- **Evidence.** `build-notes.md` table: flywheel "3 features → 4 (dev. 3)" and crankshaft "2 → 3 (dev. 4)", both "geometry pass, feature count fail". `test-run-3.md`: piston "1 hole (through both sides) → 1 feature, 2 cylinder faces". `SKILL.md:291` and `docs/build-spec.md:36` require counts but never define what a feature or a hole is.
- **Impact.** The gate the whole pipeline trusts reports failures on parts with exact bbox and volume; a user or overseer can't tell a real failure from a counting artefact without reading the notes.
- **Proposal.** Gate on body count, bbox with coordinates, volume and hole count (holes = cylindrical through/blind openings, not faces); feature count becomes "spec features N" for information, and a builder reports its own count with the mapping. Write the definitions in build-spec.md § EXPECT.

## 3. `lint_spec.py` passes specs that break the rules it is meant to guard (M)

- **Evidence** (runs in this session):
  - `showcase/engine/specs/engine-v2.assembly.txt`: 0 errors, although it has PARAMETERS, START POSITIONS and APPEARANCE lines, numbered MATES with the DRIVER inside them and `DRIVER: mate 9`, all forbidden by `SKILL.md:277–279`. `lint_spec.py:69–70` returns after the header and index checks for any assembly or delta. Test-run-2 finding 6 named this; it was fixed in SKILL.md only.
  - `block-v2.txt` line 5 "through all, both directions" and line 6 "ring between circles", `flywheel-v1.txt` line 9 "Spoke holes": four holes in one cut instead of one hole plus a pattern: 0 errors, against `SKILL.md:162–163`.
  - Axis mapping: build-notes § About the spec files says three of six specs lacked it; lint has no check (`SKILL.md:287` requires it per file).
  - Unused-parameter false warnings on ranges (`x 0..piston_d/2`): 4 in test run 3 (`test-run-3.md` finding 1), reproduced here on `piston-v1.txt`, `wrist-pin-v1.txt`, `frame-v1.txt`; `flywheel-v1.txt` gets 2 more. (A parallel session is editing `lint_spec.py` now; this one may already be fixed.)
  - Assembly references: test run 3's mates name `Pin body axis` and `Pin hole axis`, which no part spec defines (`test-run-3.md` § Assembly, deviations); lint can't see part specs.
- **Impact.** "Lint clean" is the only automatic check a user runs before a CAD build (METHOD.md § Repeat it, step 2); it currently signals clean on the drift that cost correction rounds in test run 2.
- **Proposal.** Assembly mode: exact line set and order, COMPONENTS `instance = part vN`, DRIVER line format, mate count = MATES lines + 1, EXPLODE one instance and one direction per step. Part mode: flag `both directions`, multi-loop sketch words (`ring`, `N circles` in one feature), a missing `sketch x =` mapping for each plane used, EXPECT without absolute coordinates. Fix the range regex.

## 4. No check across the spec set (M)

- **Evidence.** `METHOD.md` § Repeat it, step 2: "Check that shared parameters have one name and one value everywhere" is a manual step. Test-run-2 finding 1 (one diameter named four ways) and the mate references in item 3 are cross-file errors no single-file tool sees.
- **Impact.** The most expensive failure in an assembly (an interface that doesn't fit) is caught by eye or in CAD.
- **Proposal.** `lint_spec.py --set <dir>`: shared parameter names with one value across specs, COMPONENTS resolve to part spec files and versions, mate references resolve to feature names (or role planes / origin / axis of a named revolve or hole) in that part's spec.

## 5. `geometry.py` covers two shapes; the engine's EXPECT volumes came from elsewhere (M)

- **Evidence.** `geometry.py:1–9`: `plate` (rounded rectangle with stepped holes) and `revolve` (half-profile about the vertical axis) only. Not one of the 11 engine parts in the two runs is a plate, and the block, conrod, flywheel and crankshaft are unions of extrudes in several directions. `METHOD.md` § Orchestration: volumes were "checked independently (`geometry.py`, midpoint grid)", the grid being an ad hoc script, not part of the skill. Test-run-3 piston EXPECT was 0.4 mm³ off by hand rounding.
- **Impact.** For anything but plates and turned parts the spec agent computes volume by hand (`SKILL.md:291` "by hand otherwise"); a wrong EXPECT volume either blocks a correct build or, worse, hides a wrong one.
- **Proposal.** `geometry.py solid`: a small CSG of extruded polygons/circles along X, Y or Z, revolves about any axis, linear and circular copies, union and subtract, integrated on a midpoint grid with an error estimate (stdlib only). Bbox comes out with absolute coordinates, the form EXPECT needs.

## 6. The builder handoff is four lines (M)

- **Evidence.** `SKILL.md:293–297` and `build-spec.md:114` say: check the CAD tool, one part at a time, never edit the spec, stop on interface changes. Everything else the two builds needed was invented by the builder: the deviation log format (build-notes.md vs test-run-3.md differ), how to resolve role references to faces (test-run-3 § Assembly: cylinders by index), what "feature" counts, the turn budget (≈ 20 turns per part, METHOD.md), the DRIVER sense when the spec omits it (build-notes asm 2), and whether to set PARAMETERS as global variables (`build-spec.md:117`; neither note says it was done).
- **Impact.** Each new builder re-derives this; results are not comparable across runs, and a spec gap (DRIVER sense) surfaces only in CAD.
- **Proposal.** A one-page builder contract in build-spec.md: deviation table format (spec line → built as → same solid y/n), EXPECT report format, reference resolution order, parameters-as-equations yes/no, what to stop on. The skill's handoff points to it.

## 7. `docs/build-spec.md` has drifted from SKILL.md (S)

- **Evidence.** `build-spec.md:48` offers `mid-plane 10` as an end condition; `SKILL.md:163` says avoid both directions and the MCP has none. Design intent rules (`SKILL.md:157–163`: one closed profile per sketch, turned parts revolve, avoid both directions) are absent from build-spec.md § Rules. `build-spec.md:122` names `sw_mcp` (test run 1) as the tested builder; runs 3 and the showcase used `solidworks-hjbaard`. `build-spec.md:18` ORIENTATION template has no axis-mapping example; `SKILL.md:239` does. `conventions.md:20,26` vs `SKILL.md:171` (item 1).
- **Impact.** A builder author reading only build-spec.md writes a builder for a different format than the skill emits.
- **Proposal.** Make SKILL.md the source for rules and build-spec.md the reference that quotes them; one pass to align, then a test that greps both for the same rule list (`tests/`).

## 8. The GIF pipeline is engine-shaped (S)

- **Evidence.** Before this run, colours, explode steps, names and the `engine-` prefix were code in `make_gif.py`; METHOD.md step 4 said "edit those for another assembly". Now they are data (`showcase/engine/gif.json`). Left: the driver dimension is a Spanish-UI name (`D1@Ángulo1`); explode steps grow together, so "then" order is not shown (build-notes asm 3); the view is fixed isometric; lights assume a document with an ambient and directional lights; the assembly spec forbids APPEARANCE (`SKILL.md:277`), so colours have no source in the spec flow; a render takes about 5 minutes for 51 frames; and two of its look fixes are SolidWorks user preferences (shadows in shaded mode, full-scene anti-aliasing), restored at the end, so a killed run leaves them changed (it happened once in this run). Resolution is capped by the SolidWorks graphics area: `SaveBMP` at a larger size only enlarges pixels and transparent faces get no anti-aliasing, so the spin (≈ 410 px tall in an 869 px window, camera fitted to the exploded state) is upscaled into the 1000 px GIF and its glass edges stay soft and stepped. Fix: a camera per phase (zoom to fit the collapsed state for the spin) with the crop mapped between the two cameras, or a smaller GIF.
- **Impact.** The next showcase needs a JSON written by hand and may need code for a non-isometric view or sequential explode.
- **Proposal.** Find the driver by mate type instead of name; `"sequential": true` per explode step; `"view": [x, y, z]`; a palette rule (ground part translucent, moving parts saturated, distinct hues) so colours need no spec line.

## 9. The Ceiling lags the builder (S)

- **Evidence.** `SKILL.md:204–207` forbids lofts through many profiles and drawings and flags organic shapes; the MCP offers `add_lofted_solid`, `loft_sketches`, `add_swept_pipe`, spline sketches and `make_drawing` (see capability map). None of them has been run through the pipeline.
- **Impact.** Users asking for anything curvier than an engine are told to simplify, though the builder may handle it.
- **Proposal.** Prove one shape per family (below) and move the proven ones out of the Ceiling; keep the rest flagged.

## Capability map

Pipeline = spec from SKILL.md → SolidWorks 2020 through `solidworks-hjbaard` → EXPECT matched. Evidence: B = `showcase/engine/build-notes.md`, T3 = `docs/test-run-3.md`, T1 = `docs/test-run-1.md` (other MCP).

**Proven end to end**
- Extrude from top/front plane, rectangle, circle and polygon profiles, blind: all parts (B, T3).
- Extrude from an offset start plane: B dev 1, T3 dev 2 (built as reference plane + blind).
- Cut blind and through all: block Bore, piston Pin bore, conrod bores (B, T3).
- Hole on a face, through: conrod, frame (T3 dev 6, `add_hole_on_face`).
- Revolve 360° of a Front-plane profile about Y: piston (B, T3), block Fin (B dev 7).
- Linear pattern: block fins ×7 (B).
- Circular pattern: flywheel holes ×4 (B dev 3).
- Assembly: insert, concentric / coincident / distance face mates via `add_mate` (B, T3).
- Plane-to-plane and point-to-plane mates, rotation lock, angle mate as DRIVER: proven, but through win32com `AddMate5`, not the MCP (B asm dev 1, T3).
- Motion and interference at 0/90/180/270°, motion every 10°: `check_motion`, `check_interference` (B, T3).
- Exploded view and turntable/explode GIF: win32com (`showcase/make_gif.py`), not the MCP.

**Offered by the MCP, never run through the pipeline**
- Fillet, variable fillet, full round: `add_fillet`, `add_full_round` (SKILL defaults them away below strict).
- Chamfer: `add_chamfer` (only in T1's bushing spec, built with `sw_mcp`).
- Shell: `add_shell`.
- Loft: `add_lofted_solid` (round sections), `loft_sketches`.
- Sweep: `add_swept_profile` (path on Front plane, starts at origin +X), `add_swept_pipe` (spline path).
- Spline and tangent-arc profiles: `add_sketch` splines, `add_extruded_spline`.
- Rib: `add_rib`.
- Thread (modelled): `add_thread`, `add_hole_wizard thread="modeled"`.
- Standard holes: `add_hole_wizard` (clearance, counterbore, countersink, tapped), `add_counterbore_hole`.
- Text: `add_text_on_face` (engrave/emboss).
- Mirror: `add_mirror` (features or whole body).
- Slots and pockets: `add_extruded_slot`, `cut_slot`, `cut_offset_pocket`.
- Draft: `draft_deg` on extrudes.
- Cone: `add_cone`.
- Multi-body: `combine_bodies`, `split_body`.
- Angled planes: `add_plane(angle_deg)` with `add_extruded_profile_on_plane`, `cut_profile_through_plane`.
- Parameters as global variables: `set_equation(s)` (no build note records using them).
- Drawings: `make_drawing`.

**Forbidden or flagged by SKILL.md's Ceiling** (`SKILL.md:201–207`)
- Freeform or organic surfaces, ergonomic shapes: flagged (the MCP's round-section loft and spline sweep would cover some).
- Lofts through many profiles: flagged.
- Visual-judgment requests ("make it look sleek"): flagged.
- Feature trees over ~25 features: split into stages.
- Drawings: out of scope (the MCP has `make_drawing`).

For a more striking next showcase, the cheapest unproven features with visual payoff are fillets/chamfers, shell, a spline profile and a sweep or round-section loft: each is one MCP call, and each needs only a Ceiling or Design-intent decision, not new tooling.
