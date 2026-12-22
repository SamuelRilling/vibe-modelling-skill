Status: approved 2026-12-22 · rev 2 ✎: screw mate, bought parts and showcase prompt on hold (user: a single linear stage is too bland next to the radial; printer or stage decided after the proof run); runs drawings + section only, ~35 turns

---
## Plan 15 · Dimensioned drawings, a cut-open GIF, and a functional showcase ready to run
**You'll be able to:**
- Get a drawing PDF that carries its dimensions.
- Get a GIF where the turning mechanism is cut open, so you see the pistons inside their cylinders.
- Run the functional showcase (a NEMA 17 linear stage around bought parts) as part of your proof run, with its prompt written and every tool it needs already built and tested.

After this, the only pending work is your proof run.

**Runs:** 1 · **Needs from you:** Q1, Q2 and a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | drawings-section-stage | opus/high | ~55 | on go, SolidWorks open |

#### 1 · drawings-section-stage
**Why one run:**
- There is only one SolidWorks, so the three parts run one after another anyway.
- The section view and the stage both change the same files: `make_gif.py`, `lint_spec.py`, `build-spec.md`, `SKILL.md`.
- One worker keeps the context.
- A part whose first check fails is dropped and reported, and the rest go on.

**Why Opus:** the section field and the screw mate are new parts of the spec format, and two of the three checks are first-time SolidWorks API work.
**Why ~55 turns:** three pieces of about 15 turns each, plus the prompt check.

**Check first** (each one only gates its own piece):
1. **Drawings.** Build the demo plate again and read the `dimensions` count `make_drawing` returns. Find out why the PDF shows none: dimensions not marked for drawing, the import call, or SW 2020.
   - If our side can fix it in about 30 lines or fewer, fix it.
   - If not, stop this piece. Write the text of a report to hjbaard instead.
2. **Section.** On a copy of the radial build (never in `D:\Escritorio\testrun0.9*`): a SolidWorks section view through the cylinder plane, made by COM, also shows in the TIFF print capture. One frame is enough.
3. **Screw mate.** In a 2-part test (screw, nut), a SolidWorks screw mate made with AddMate5 moves the nut by the lead when the angle driver turns.

**Builds:**
- **Drawings:** the fix from check 1. The "dimensions not guaranteed" line in `solidworks.md` goes once dimensions show.
- **Section view:** an optional RENDER field `section <mm>`: a plane normal to the view direction, that many mm from the assembly origin, with the camera side cut away.
  - It applies to the turn frames. The explode shows whole parts.
  - Changes: `make_gif.py` makes it, `lint_spec.py` checks it, `build-spec.md` § Render documents it.
  - `SKILL.md`'s render rule proposes a section when the moving parts sit inside a closed housing, in place of a translucent housing.
- **Screw mate:** a new MATES relation, `screw <lead> mm/turn`. Changes: `lint_spec.py`, `assembly.py`, `build-spec.md`. The DRIVER stays an angle (the screw turns, the carriage follows), so the motion check and the GIF need no new driver kind.
- **Bought parts:** `solidworks.md` line 84 says that with no model in the folder, the skill writes a simplified part file named by the designation. It has the envelope plus every interface feature, display detail off, and is grey in COLOURS. Nothing is downloaded.
- **Showcase:** `showcase/linear-stage/PROMPT.md` holds only the prompt and the change turn (Q1, Q2). The phrase-by-phrase analysis comes after your proof run.

**Done when:**
- The demo plate's PDF shows dimensions; I open it.
- The radial copy's stills show the cylinders cut open with the pistons inside; I look at them.
- A test stage assembly built with `build.py` (screw, nut-carriage, base) passes, with EXPECT carriage origins at DRIVER 0, 360 and 720° moving by one lead per turn.
- One fresh subagent gets the Q1 prompt with no CAD and writes only its first reply. That reply proposes a screw mate, simplified models of the bought parts and a section view. I read it.
- Touched tests pass, then the full suite once.

**Q1** The functional showcase prompt? *I'd pick: "Model a linear stage driven by a NEMA 17 stepper: a T8 lead screw (8 mm lead) turns in two 608 bearings and moves a carriage along two Ø8 guide rods, 200 mm of travel. Make a GIF that shows the carriage travelling end to end, then its exploded view. Display model." Then "send".*

**Q2** The change turn? *I'd pick "make the travel 300 mm": the base, screw and rods all follow from one global variable, which is the 0.10 feature. The 608 → 6001 idea from the earlier notes doesn't fit a T8 screw: a 6001 needs a 12 mm journal.*

**Defaults:**
- The section cuts the turn only; the explode shows whole parts.
- The section plane is always normal to the view, set by one offset.
- Bought parts are simplified models the skill writes itself.
- A drawing fix larger than about 30 lines → stop and report.
- Version → 0.12.0. Push after merge → ask.

**Cut by ponytail:**
- A sliding (distance) driver: the screw mate gives the stage its motion.
- Downloading vendor CAD for bought parts.
- A section during the explode.
- Section planes at any angle.
- Gear mates.
- A full GIF render in the done check: stills prove the cut, and your proof run renders the full GIF.
- Dimensioned assembly drawings.
- The analysis of the showcase prompt before it has run.

**Go:** clears run 1 and its merge into main. Not a push.

ctx 50%
---
