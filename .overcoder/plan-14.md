Status: approved 2026-12-22 (Q1, Q2: as recommended)

---
## Plan 14 · Three modes: plan and build, refine, full
**You'll be able to:** start in the default mode and get one design reply followed by the build, as now. Or say "refine" and have the skill ask until as little as possible is guessed, each question with its proposed answer. Or say "full" to get the same, plus a short menu of the extras the skill can add, which you tick in the same reply.
**Runs:** 1, after plan 13's run 2 is merged · **Needs from you:** Q1, Q2 and a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | modes | sonnet/medium | ~40 | after plan 13 run 2 is merged, SolidWorks open |

#### 1 · modes
**Builds:**
- **Modes table:** in `SKILL.md`, three modes replace draft / normal / strict.
  - **default:** today's normal mode, unchanged.
  - **refine:** questions until nothing that changes fit, function or size is guessed. Questions go out in one batch per turn, each with a proposed answer, so you can reply "yes" or change just one. It ends with the usual "Send now or change anything?". It keeps the rule against bare questions.
  - **full:** refine, plus a menu of extras after the design.
  - Picked from your words ("refine", "full"), switchable at any time. The display detail level stays a separate switch.
- **The menu:** one line per extra, each with its default, off unless you switch it on. It lists only extras the build can deliver today:
  - GIF (turn and explode) and its stills
  - colour scheme
  - SolidWorks global variables (from plan 13)
  - STEP / STL export
  - 2D drawing (the hjbaard `make_drawing` tool)
  - the "comments" item from Q1, if it maps to something the build can do
  - The menu lives in one list in `SKILL.md`, so adding an extra later is one line.
- **Drawings:** `SKILL.md` no longer says "Drawings: out of scope".
- **README:** the modes are described in one place.

**CHECK FIRST:**
- `export` (STEP) and `make_drawing`, called from a part file through `build.py`, each write their file for a small example part.
- An extra that fails stays off the menu, named in the report.

**Done when:**
- Two fresh subagents get the radial prompt with no CAD, one with "refine" and one with "full". They write only the first reply.
  - The refine reply asks its questions in one batch, each with a proposal.
  - The full reply adds the menu, which lists only extras that passed CHECK FIRST.
  - I read both.
- Touched tests pass, then the full suite once.

**Q1** What do "comments" and "rendered plans" mean? *I'd read "rendered plans" as 2D drawing sheets (PDF), from hjbaard's `make_drawing`. I'd read "comments" as design notes written into the model: feature names and a note per part on why each size is what it is. If you meant something else, say so and that line changes.*

**Q2** What happens to draft mode? *I'd fold it into default. Default already proposes every value, and draft only reported fewer assumptions, so a fourth mode adds a choice without adding a result.*

**Defaults:**
- Refine asks questions but never a bare one: each comes with a proposed value, the core rule kept.
- The menu has no extra that doesn't build today. A cut-open view comes later as its own renderer run.
- Version 0.10.0, or the next minor after plan 13.

**Cut by ponytail:**
- A fourth mode for draft (Q2 default).
- A cut-open view in this run: it's renderer work, not mode text, and would be its own run.
- A settings file for modes: your words pick the mode.
- A CAD build in the done check: modes change only the first reply, and CHECK FIRST already proves each extra builds.
- A separate test of every extra in a full build.
- Engraved text in the menu: nobody asked for it; it can be one more line later.
- A subagent check of the default mode: it doesn't change, so its check would prove nothing.

**Go:** clears run 1 and its merge into main.

ctx 78%
---
