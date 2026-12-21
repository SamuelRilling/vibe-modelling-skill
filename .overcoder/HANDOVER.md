# HANDOVER · 2026-12-21 · local_b7984e29-5612-42f5-aa66-72219428c1d7
Successor: #6
Plans: .overcoder/plan-12.md (proposed, no go yet)
In flight: none
Next action: show the user plan-12 (re-read it critically first) and wait for a go in your session. Run 1 also needs SolidWorks open: check `tasklist` for SLDWORKS.exe before dispatching.
Pending: 1 assembly-script (opus/high) → 2 part-script + results (sonnet/medium) → push (user's yes) → 3 proof run (the user runs it)
Waiting on the user: "start runs 1 and 2 of plan 12?" The answer was "handoff first", which is not a go. I recommend yes.
Cleared by the user: nothing open. The 0.8.3 patch was asked for and is merged (0de6b77), not pushed.
Only in my context:
- The user judged the 0.8.2 GIF ("it looks good") and wants results considerably better than stock, with fewer failures. Token cost comes second, with stock's as the ceiling.
- They paste the CAD session's replies here and expect a verdict: check it against the transcript, not the paste alone.
- They compare how a run feels (stops, waiting, failures), not only totals.
- Suspicion: plane mates and an angle mate at 0° through COM `AddMate5` are proven once (docs/test-run-3.md, SolidWorks 2020). Make it run 1's CHECK FIRST.
- Suspicion: run 2's 4 M gate is an estimate. Scripted part builds have never been measured. I only proved that plain Python can call the MCP (4.6 s start, 88 tools), with SolidWorks closed.
- Run 1 makes some 0.8.3 rules in solidworks.md obsolete ("Writing the specs", the DRIVER 90° trick, start poses): it must delete them, not add beside them.
- `set_component_transform` rotates about the assembly axes, X then Y then Z; the PLACED lines use the same order.
- Run 3 (0.7.0) can't be re-measured: its transcripts are gone from ~/.claude/projects. Its numbers live in control-comparison.md.
- The user's 5-hour limit hit 99 % during the 0.8.2 run: check get_usage before a CAD run or the proof run.
Don't redo: why the main session is expensive (plan-12, finding 2; fixed by fewer hand-offs, not by rules) · failure counts per run (plan-12) · whether the stock run was clean (control-comparison.md) · grouping parts into about 4 builders (saves only about 0.7 M, est.; it is run 2's fallback)

## Map
What it is: a public agent skill that turns part and assembly requests into build specs, plus scripts for SolidWorks; Claude Code plugin and plain skill folder. User: Samuel, Windows 10, SolidWorks 2020 in Spanish. [read]
Run/check:
- `uv run --with pytest pytest tests -q`: 41 passed, 1 skipped, seconds [told, sw-patch-083]
- `claude plugin validate --strict .` in the skill folder [told]
- `uv run skills/vibe-modelling-skill/scripts/lint_spec.py <spec>` [read]
- `python .overcoder/count_tokens.py <transcript.jsonl>…`: tokens, messages and calls per transcript; subagents are in `<session>/subagents/` [ran]
- `make_gif.py` on 276 frames takes about 14 min; needs SolidWorks running and the assembly closed [read]
- CAD work runs one session at a time: there is one SolidWorks. A closed SolidWorks fails every CAD run.
Files:
- skills/vibe-modelling-skill/SKILL.md → generic rules, first-reply format, spec templates [read]
- skills/vibe-modelling-skill/solidworks.md → rules for the hjbaard MCP and Claude Code [read]
- skills/vibe-modelling-skill/build-spec.md → spec format reference [read in part]
- …/scripts/lint_spec.py → spec checks; `read_assembly` parses the assembly spec for make_gif.py; `read_placed` holds the error run 1 removes [read]
- …/scripts/make_gif.py → COM renderer; its helpers (`method`, `instances`, `driver_dimension`, `axis_in_assembly`, `solidworks`) are what run 1 should reuse [read]
- …/scripts/geometry.py → bbox and volume maths [told]
- showcase/engine/ → single-cylinder engine, 6 SLDPRT + specs: run 1's second test [told, STATE]
- D:/Escritorio/testrun 081/radial5/ → the 0.8.2 run's 11 parts, specs v1/v2, assembly and GIF: test input for runs 1 and 2. Copy it, never write there [read]
- ~/AppData/Roaming/uv/tools/solidworks-mcp/Lib/site-packages/solidworks_mcp/session.py → the MCP's code, the final word on a tool limit [read in part]
Main flow: prompt → skill's first reply → user sends → specs written and linted → builder subagents make SLDPRT → assembly builder → make_gif.py → GIF. Writes only in the user's project folder.
Invariants and traps:
- The user's plugin comes from GitHub: a merge reaches them only after a push, `claude plugin marketplace update vibe-modelling` and `claude plugin update vibe-modelling-skill@vibe-modelling`.
- SKILL.md stays harness-agnostic; SolidWorks and Claude Code rules go in solidworks.md (user ruling).
- The separate-pins rule was removed on purpose; the prompt asks for the pins.
- showcase/ is evidence: only the updates plan-12 names, after a good proof run.
- The MCP mates faces only, and its circular pattern finds the axis by a face's bounding-box centre.
Thin: geometry.py, tests/, docs/ beyond the investigation and study files, most of the MCP's part tools.
