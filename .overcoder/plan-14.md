Status: approved 2026-12-22 · rev 2 (seat #7 review)

---
## Plan 14 · Three modes: default, refine, full · rev 2
**You'll be able to:**
- **default:** today's reply, then the build. Nothing changes.
- **refine:** the skill asks numbered questions, each with its proposed answer, until nothing that affects fit, function or size is a guess. You answer in one line, like "1 yes, 3: 8 mm".
- **full:** refine, plus a menu of extras to switch on: GIF, STEP/STL per part, a 2D drawing (PDF) per part, design notes.

**Runs:** 1 · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | modes ✎ | sonnet/medium | ~40 | on go, SolidWorks open |

#### 1 · modes
**Builds:**
- `skills/vibe-modelling-skill/SKILL.md`:
  - **Modes table:** draft, normal and strict become default, refine and full.
    - **default** is normal, word for word.
    - **refine** resolves to strict's depth (every **S** field). Every Proposed row that affects fit, function or size goes out as a numbered question with its proposal, in one batch. The next turn asks only what the answers opened. It ends with "Send now or change anything?".
    - **full** is refine plus the extras menu.
    - The mode is picked from your words ("refine", "full", "production part" → refine). Display detail stays a separate switch.
  - Legend at line 68 ✎: "D, N = every mode; S = refine and full". The 20 checklist items keep their letters.
  - The other mode mentions ✎:
    - line 32: "strict" → "refine, full".
    - line 223: drop "Drawings: out of scope".
    - line 244: Tip shows in default and refine.
    - The "Draft mode: at most 6 lines" rule goes.
  - The **Mode:** tag in the output format is updated.
- **Menu** ✎: SKILL.md says full lists the extras the connected builder offers, one line each, off unless switched on. The SolidWorks list lives in `solidworks.md`, which keeps SKILL.md generic for the general version:
  - GIF + stills, colours included
  - STEP / STL per part (`export`)
  - 2D drawing per part, as PDF (`make_drawing`)
  - design notes
- **build.py** ✎: `export(...)` and `make_drawing(...)` lines in a part file run after `save_part` (hjbaard: "Save the part first"). Relative paths resolve next to the part file. A failed extra is a FAIL line in the report, and the saved part stays. Add one test to `tests/test_build.py`.
- **Design notes** ✎ (default): a `# why` comment on each value in `params.py` and on each part file's steps. No hjbaard tool writes notes into SolidWorks.
- `README.md` line 35 describes the three modes. `plugin.json` goes to 0.11.0.

**CHECK FIRST:**
- A small example part file with an `export` STEP line, an `export` STL line and a `make_drawing` PDF line, built through `build.py`, writes all three files. The PDF path goes in the report, and I open it.
- An extra that fails stays off the menu and is named in the report.

**Done when:**
- One fresh subagent gets `showcase/radial/PROMPT.md` + "using SolidWorks" + "full", and writes only the first reply. Its reply has the numbered questions with proposals, which proves refine, and the menu, listing only extras that passed CHECK FIRST. I read it.
- Touched tests pass, then the full suite once.

**Defaults:**
- Design notes → `# why` comments in the Python files, not a SolidWorks custom property: no MCP tool for it, and the COM route adds code to build.py.
- STEP/STL → per part only. Assembly STEP comes when asked for.
- Version → 0.11.0.

**Cut by ponytail:**
- The refine subagent: full's reply proves refine too.
- Global variables on the menu: always on since 0.10.0.
- The colour scheme item: part of the GIF item.
- A COM custom property for notes.
- Assembly export.
- Relabelling the 20 D/N/S items: one legend line does it.
- Rev 1's Q on notes: defaulted, since there is a clear winner.

**Go:** clears run 1 and its merge into main.

ctx 36%
---
