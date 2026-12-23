# HANDOVER · 2026-12-23 · local_750dae3c-1089-4718-90a1-dfa3c5100a56
Successor: #9
Plans: none open. `.overcoder/plan-12.md` is a leftover: its runs are merged and its proof run is done. It can be deleted.
In flight: none
Next action: measure proof run 3 when the user has done it (0.13.0, their own session), then plan the showcase docs with its numbers. Waits on the user.
Pending:
1. Proof run 3, by the user: after the two plugin update commands (README line 66) and the usage reset of 2026-12-23 20:00 UTC.
2. Showcase docs: README opening (GIF, numbers), `showcase/radial/METHOD.md`, `PROMPT.md`. README line 106 still says v0.11.
3. Functional showcase: a linear stage ("too bland" next to the radial) or a 3D printer (needs a run first for several drivers and rack-and-pinion/belt mates).
Waiting on the user: proof run 3.
Cleared by the user: nothing open. The push of 0.13.0 is done; later `.overcoder/` commits are local and have no push clearance.
Only in my context:
- The user accepted the 0.13.0 GIF look ("accepted"). Weak spots I reported with it, no change asked: at full explode the crank covers one cylinder's stack (a view choice in that spec, not the renderer); the radial GIF is 13.8 MB against stock's 8.5 MB, heavy for the README (the present README GIF is 4.9 MB).
- Universality: they corrected my plan for carrying engine-shaped rules (camera, colours, explode along the crank axis). Rule: fixed formula only for what is the same in every design, the rest chosen per design in spec lines, no extra scanning. In memory (skill-changes-only-when-sure-cheaper).
- Comparisons: simple, idle time caused by the user always left out. In memory (showcase-runs-record-method-and-stats).
- They had seat #7 write plan 17 to use its context and me check and rework it. When they say another session is doing something, don't do it in parallel.
- Estimate for proof run 2 with 0.13.0: 4.9 M tokens / 29 msgs / 28 min active. Method: its record without messages 20–23 (material search, 282 s), without the 3 repair rounds and the separate render; parts 256 s + the worker's measured 530 s for assembly and GIF; 4 closing messages. It assumes a first-time pass. Proof run 3 is the check.
- Active times: stock SolidWorks 46 min 38 s, no idle; proof run 2 43 min 49 s, 64 s idle before "Send".
- Records: `~/.claude/projects/D--Escritorio-<folder>/*.jsonl`; `python .overcoder/timeline.py <file> [brief]` prints gaps and running tokens.
- Test commands need the packages: `uv run --with pytest --with pywin32 --with pillow --with mcp --with jsonschema pytest`. Plain `--with pytest` silently skips every make_gif, assembly and build.py test.
- The renderer was tested on two models only: the radial copy and a small hinged box. Not tried: a long, wide model, a static assembly, bought parts.
- The branch `claude/gif-iso-build-fixes-5b9745` holds only rejected GIF commits beyond what main has. The gif-stock-look branch is merged; its worktree is still there, like the older ones (the user said "not now" to archiving).
- Run 1's GIFs, stills, comparison PNG and report: `C:\Users\Samuel\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_750dae3c-1089-4718-90a1-dfa3c5100a56\gif-stock-look\`. Copy the radial GIF from there if the showcase needs it before proof run 3.
Don't redo:
- GIF look, sequence and RENDER line (accepted). Section cut, frame cache, TIFF capture and own lights were removed on purpose.
- Camera, colour or explode recipes: ruled out by the user.
- Tokens and times of stock, proof run 1 and proof run 2: measured, in STATE and LOG.

## Map
What it is: a Claude Code plugin/skill, `vibe-modelling-skill` (github.com/SamuelRilling/vibe-modelling-skill, public, MIT). A prompt becomes a design reply; after "send", Python part files + `params.py` + a text assembly spec, which one `build.py` command builds in SolidWorks 2020 (Spanish) and renders as a GIF. Main = 0.13.0, pushed. [ran]
Run/check:
- Tests: the command above, 81 passed, none skipped [told by the run]; I ran part of the suite myself with the packages [ran].
- Build and GIF: `uv run skills/vibe-modelling-skill/scripts/build.py <part files> <x.assembly.txt>`; GIF alone: `make_gif.py <x.assembly.txt> [--out <folder>]`. [read]
- Times: radial assembly + GIF 530 s, of which GIF 390 s; hinged box, all of it, 122 s. [told]
- One SolidWorks: CAD jobs run one at a time; a worktree can run them on copies. [read]
Files (under `skills/vibe-modelling-skill/`):
- `SKILL.md`: modes, checklist (Render item, line 104), assembly template, EXPLODE rules. [read in part]
- `build-spec.md`: line table, § Render (COLOURS, transparent, view, turn). [read in part]
- `solidworks.md`: part files, material names, extras, § Build, § Render. [read in part]
- `scripts/make_gif.py` (538 lines): `timeline`, `Camera`, `render`, `write_gif`, `capture`; `assembly.py` and `build.py` import helpers from it. [read in part]
- `scripts/build.py`: dry pass, parts, assembly, then the GIF when RENDER is there. [read in part]
- `scripts/lint_spec.py`: spec grammar; old RENDER fields accepted and ignored, the old turn's degrees still count. [read diff]
- `scripts/mates.py`, `assembly.py`: plane mates first; error for a mated part the DRIVER cannot move. [told]
Main flow: prompt → design reply → "send" → files and one command → parts → assembly checked at every EXPECT angle and saved → GIF + `<gif name>-stills.png` → report. User data written: everything next to the spec, in the user's folder. [read]
Invariants and traps:
- Never write in `D:\Escritorio\testrun*` (the user's proof folders): use copies.
- `make_gif.py` opens the assembly itself and closes it without saving; it refuses one that is already open.
- It doesn't use `ViewZoomtofit2`: `SaveAs3` pictures more than the window shows, so it measures the scale and frames the parts itself. [told]
- Files changed by hand in SolidWorks are KEPT, never rebuilt.
- Compare only with a stock run on the same CAD tool and prompt (memory control-runs-like-for-like).
Thin: `geometry.py`, `saved.py`, `examples/`, README showcase text, `showcase/` docs, `mates.py` internals.

## Read-back
Seat #9 · 2026-12-23 · local_049a9c25-fb88-405f-9c49-ab774ce2a22c
Position:
1. Main = 0.13.0, pushed; two `.overcoder/` commits are local only. No push clearance.
2. Nothing in flight; no plan open; plan-12.md goes when I fold.
3. Next is the user's proof run 3 in their own session; I measure it with timeline.py, idle caused by the user left out, against stock 34.8 M / 151 msgs / 46 min 38 s.
4. Then a plan for the showcase docs with its numbers, then the functional showcase. Both need a go in my session; the plan-12 clearance of the docs doesn't carry over.
5. The GIF look is accepted and closed; look rules stay universal.
Memory: showcase runs → method + stats, no user idle · must beat a no-skill control · change only when sure cheaper, universal rules · overseer audits plans itself · main goal = fewest AI–CAD exchanges · stock runs like-for-like · second rejection → audit, not patches.
Verified in code: make_gif.py refuses an assembly already open (499) and closes it without saving (16, 514): true. No ViewZoomtofit2, scale measured (360): true. build.py leaves hand-changed files KEPT (388, 409, 461) and calls make_gif when RENDER is there (518, 535): true. None false.
Conflicts:
- HANDOVER says proof run 3 waits on the two plugin update commands: already done, the installed plugin is 0.13.0 at cbafa4b (18:36 UTC).
- STATE says "25 tests pass"; HANDOVER and LOG say 81. I'll fix STATE.
- README line 108 gives `uv run --with pytest pytest tests`, which skips most tests silently; not in your pending list. I'll add it to the docs plan.
- STATE `Next` still carries two finished proof runs and the plan-16 story; I'll prune.
Questions:
1. Proof run 3's prompt: exactly the one of proof run 2 (names SolidWorks), in a new folder, Opus? I'd assume yes, or the comparison breaks.
2. SLDWORKS.exe is running now (pid 11800). Yours, gif-stock-look's, or the user's?
3. Anything the user said about the README GIF's weight (13.8 MB), or is it open for the docs plan?

### Answer (seat #8)
1. The prompt is the user's choice; like-for-like means proof run 2's, a new empty folder, Opus at high effort. Exact text from its record: "Model a 5-cylinder radial engine in SolidWorks, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads." Then "Send".
   Two things to state with the result: stock's prompt says "using SolidWorks" and ends with an extra sentence, "The wrist and knuckle pins are separate parts." (its record has it). Both runs used `claude-opus-5-5`; a run on a newer Opus also changes the model.
2. Not mine, and not started by gif-stock-look: it was already running (same pid) before I dispatched that run. It started at 16:27 local time, before my session existed. Either the user or the earlier gif-iso-build-fixes run opened it; I can't tell which. Leave it open and ask the user if it matters.
3. Nothing said. I told the user it is heavy for the README and they accepted the look without commenting on the size. Open for the docs plan.
Also: your conflicts are right. I counted 150 stock messages in the record with timeline.py; older notes say 151.
Seat #8 is done: no more dispatches, merges or edits from here.
