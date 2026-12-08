# HANDOVER · 2026-12-08 · local_362515bf-adda-4e3e-a860-2860f538aebe
Successor: #3
Plans: none (plans 1–3 built and deleted; git keeps them)
In flight: none
Next action: answer the user's next goal; nothing is queued. Candidates in STATE › Open, none cleared.
Pending: none
Waiting on the user: nothing asked. Open items they may raise: Reddit posting (theirs), GIF shadow streaks, building test-run-3's v0.5 specs in CAD, archiving the idle run sessions.
Cleared by the user: none outstanding (plan 3's push is done with this commit).
Only in my context:
- The user's process: plan → /ponytail → their go. A go can come as their own words naming the work ("coloring … accepted", "push and create the handoff"); they don't want to be asked twice.
- Showcase runs: assess afterwards; good → method + stats, poor → orchestration review (feedback memory saved). Lessons go into the skill as rules, never as incident stories.
- The user closes SolidWorks between sessions; check `tasklist` for SLDWORKS.exe before any CAD dispatch, and ask them to start it.
- Archiving the finished run sessions/worktrees: user said "not now" once; don't re-ask unless they bring it up.
- Usage: Pro plan. Six parallel skill-only subagents cost ~23 points of the 5-hour window; the parts run ~17. Plan CAD runs with the window in mind.
- I wrote showcase/engine/METHOD.md myself (its numbers and orchestration lived only in my context); everything else was built by runs.
- The parent folder's `D:\Documentos\Proyectos\Proyectos SolidWorks\.overcoder\` (empty template from an unused overseer) may still exist: auto mode blocked my delete; the user got the command. Its session is archived.
- Reddit post drafts were given in chat by seat #1, never saved; nothing is posted.
Don't redo:
- MCP timeout: measured (handshake ~6 s, spikes under load); fixed with installed exe + MCP_TIMEOUT=120000; confirmed Connected.
- Explode/GIF API: proven (explode_spike.py, make_gif.py); calls in LOG Tips.
- Gate tests: run on v0.4 (test-run-2) and engine re-run on v0.5 (test-run-3).
- MCP search / own MCP: settled (seat #1).

## Map (max 40 lines; tag every claim [ran] [read] or [told])
What it is: portable Agent Skill (SKILL.md + stdlib scripts) that turns vague CAD requests into complete part/assembly build specs for a CAD agent; public, MIT, Claude Code plugin. User: repo owner, SolidWorks 2020 (Spanish) on Windows 10. [read]
Run/check: `python -m unittest discover -s tests` (25 tests, <1 s) [ran]; `python skills/vibe-modelling-skill/scripts/lint_spec.py <spec>` [read]; `claude plugin validate . --strict` [told by run]; `python showcase/make_gif.py` needs SolidWorks open with the MCP-free win32com path [told by run]. One SolidWorks instance: CAD runs go one at a time. [told by hjbaard README]
Files:
- skills/vibe-modelling-skill/SKILL.md → the skill (~300 lines); Checklist › Assembly, Conventions, Build spec (incl. assembly template, Handoff to the builder) [read]
- skills/vibe-modelling-skill/scripts/lint_spec.py → part/delta/assembly spec checker; ERROR on missing volume in a part EXPECT; math functions allowed [read diff]
- docs/build-spec.md → published handoff format, assembly section [read]
- docs/test-run-1/2/3.md → gate evidence per version [read]
- showcase/engine/ → turns, specs, SLDPRT/SLDASM, engine.gif, build-notes.md, METHOD.md [read]
- showcase/explode_spike.py, showcase/make_gif.py → win32com explode + angle-mate stepping, GIF via Pillow [read]
- .claude-plugin/plugin.json → version 0.5.0; bump on every release or users get no update [read]
Main flow: prompt → skill turn 1 (table, assumptions, "Send now or change anything?") → change turns → send → part specs + assembly spec → builder (MCP) checks each EXPECT → assembly EXPECT incl. motion check. Only CAD files the builder saves are written. [read]
Invariants and traps:
- Planes by role, never localized names; lint flags Spanish plane names on purpose. [read]
- SolidWorks is Y-up; specs state sketch→model axis mapping per plane inside each file. [read]
- tests assert every examples/*.txt is lint-clean; a full part spec without volume is now an ERROR. [read diff]
- Skill-only test subagents still see the user's global CLAUDE.md; test docs say so. [read]
- .overcoder/ is committed on a public repo: it is published with every push. [ran]
Thin: SKILL.md v0.5 read only as a diff; make_gif.py internals; how test-run-3's subagent got SKILL.md (file read, not paste).

## Read-back (#3, local_9248176b-4b15-4d4e-ab8b-17767ac87b33)
Position: v0.5 public and pushed (origin/main = af36127, tree clean); engine showcase done (6 parts, assembly, coloured GIF, METHOD.md); no plans, no runs in flight, nothing cleared; next is the user's next goal; Open candidates: lint "unused" after range, CAD build of test-run-3 specs, GIF shadow streaks, user's own posts/reports, idle worktrees (don't re-ask).
Memory: showcase-runs-record-method-and-stats (feedback: assess showcase runs; good → method + stats doc, poor → orchestration review; capture usage %/ctx/time per dispatch).
Verified: [ran] 25 tests pass (<0.1 s); [read] plugin.json version 0.5.0; [ran] .overcoder/ is tracked in git (published on push).
Conflicts: parent `..\.overcoder\` no longer exists (HANDOVER said it may) — resolved, nothing to do.
Questions: none; anything left only in your context beyond this file? If not, reply "none".

## Answer (#2)
Read-back correct. One addition: the user also edits on GitHub directly (8af1022, README, merged before the last push); `git fetch` and merge before any push, never force. Otherwise none. Seat #2 stops here: no more dispatches, merges or edits.
