# HANDOVER · 2026-12-21 · local_fb33b465-3b2c-44da-bf51-85a400cb1b3a
Successor: #7
Plans: .overcoder/plan-12.md (rev 5; run 1 merged, run 2 open)
In flight: none
Next action: show the user plan 12 run 2 (rev 5, changes marked ✎) and wait for a go in your session. It needs SolidWorks open.
Pending: 2 assembly-script (opus/high) → push (user's yes) → 3 proof run (the user runs it) → faster render and SolidWorks global variables
Waiting on the user: a go for run 2 as rev 5. I recommend yes.
Cleared by the user: run 2 as rev 4 was cleared in this seat ("send the runs in series"); rev 5 changed it, so it needs a new go. Nothing else.
Only in my context:
- The user wants the leaner session (unneeded plugins off) from this prime on, for every run. Sessions you dispatch should inherit it. Tokens are then no longer comparable with stock one to one: compare messages and CAD exchanges too.
- The user likes to analyse a plan before the go, asks for more optimisations, and wants risks double-checked with data and ponytail rerun after every change. Expect "review it yourself first".
- The user left the smaller decisions to me ("all as your call").
- Not measured: where the 2.5–4 s per CAD call go (server, SolidWorks, redraw). `CommandInProgress` is my best lead, from a comment in the server's session.py (`_command_in_progress`).
- Suspicion: 46 inserts plus 45 placements at ~3 s are already ~4.5 min. Inserting through COM with the pose in one call may be needed if holding CommandInProgress doesn't help.
- cad-script left SolidWorks running (it had started it).
- `.claude/settings.local.json` holds the compact hook; it is listed in .git/info/exclude.
Don't redo: the phase comparison with stock (plan-12, below the plan) · why exchanges are the cost (plan-12 audit) · the review of build.py (done by me; no blocker) · Q1 (ruled: part file replaces the text part spec with SolidWorks)

## Map
What it is: a public agent skill that turns part and assembly requests into complete definitions and builds them in SolidWorks 2020 (Spanish) through hjbaard's solidworks-mcp; Claude Code plugin and plain skill folder. User: Samuel, Windows 10. [read]
Run/check:
- `uv run --with pytest pytest tests -q`: 42 passed, 1 skipped [told]; test_build.py takes ~20 s, it starts the server [ran]
- `claude plugin validate --strict .` in the skill folder [told]
- `python .overcoder/count_tokens.py <transcript.jsonl>` [ran]
- CAD runs: one at a time, one SolidWorks. Check `tasklist` for SLDWORKS.exe [ran]
Files:
- skills/vibe-modelling-skill/SKILL.md → generic rules, main goal, spec templates [read]
- …/solidworks.md → part files, signatures, main-session rules; the assembly half is what run 2 replaces [read]
- …/build-spec.md → spec format reference; PLACED and EXPECT rows change in run 2 [read]
- …/scripts/build.py → dry pass, build, report; run 2 adds the assembly spec to it [read]
- …/scripts/lint_spec.py → `read_assembly`, `read_placed` [read]; …/scripts/make_gif.py → renderer, `--stills`, COM helpers to reuse [read]
- D:/Escritorio/testrun 081/radial5/ → 0.8.2 parts and specs, test input: copy, never write there [read]
- docs/test-run-3/ → single-cylinder engine, second test; poses at 0° are not in its spec [read]
- ~/AppData/Roaming/uv/tools/solidworks-mcp/Lib/site-packages/solidworks_mcp/ → server.py (tools), session.py (behaviour) [read in part]
Main flow: prompt → first reply with params.py as its check → user sends → part files and build.py in one message → report → assembly (run 2) → stills → make_gif.py → GIF. Writes only in the user's project folder.
Invariants and traps:
- `add_mate` refuses 0° and 180° and takes faces only: mates go through COM `AddMate5` in run 2.
- `save_part` overwrites silently.
- `mcp` is pinned below 2 in build.py; version 2 renames `inputSchema`.
- The user's plugin comes from GitHub: a merge reaches them only after a push and the two plugin update commands.
- SKILL.md stays free of any one CAD program or AI product (user ruling).
Thin: geometry.py, the server's assembly code, docs/ beyond the investigation and study files.
