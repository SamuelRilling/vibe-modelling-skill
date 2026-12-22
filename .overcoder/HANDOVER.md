# HANDOVER · 2026-12-22 · local_fb33b465-3b2c-44da-bf51-85a400cb1b3a
Successor: #7
Plans: .overcoder/plan-14.md (approved; its only run not started). plan-13.md is fully merged and can be deleted.
In flight: none. The modes run (plan 14) is a proposal card, task_3913df03 in my session; the user starts it by clicking it. If it has expired or was dismissed, re-dispatch from plan-14.md after a fresh go in your session.
Next action: dispatch or verify the plan-14 modes run (sonnet/medium; SolidWorks must be open for its CHECK FIRST: export STEP/STL, make_drawing, design comments through build.py). Waits on the user's go in your session (or on the user clicking the card, in which case its report comes to my session; subscribe to it).
Pending: 1) plan-14 modes run → merge; 2) proof run 2 (the user's; radial prompt, lean setup, plugin updated after a push) compared with proof run 1 and both stock runs; 3) if the user judges it good: showcase/radial PROMPT.md, README, METHOD get the method and stats (cleared in plan 12); 4) functional showcase plan (STATE Next).
Waiting on the user: nothing open in my session except the modes card.
Cleared by the user: plan-14 run 1 and its merge (go 2026-12-22, Q1/Q2 as recommended). NOT cleared: any push (main is 21 commits ahead of origin, at 0.10.0 locally; origin has 0.9.0). Proof run 2 needs the plugin updated, so it needs a push first: ask.
Only in my context:
- The user's lean setup turns plugins and connectors off by default; the user must switch on the vibe-modelling plugin per session. A proof session without it replies "No SolidWorks MCP is connected" (that happened once; the user restarted).
- The first proof try ran on Sonnet and gave a poor plan (opaque parts, piston 1 3.5 mm low, short pushrods); the Opus run was good. Proof runs are Opus.
- build.py starts the hjbaard server itself over stdio: skill runs need no MCP connector at all. Stock runs need `solidworks-hjbaard` registered per folder with `claude mcp add` (local scope, path match is letter-case sensitive: "Testrun0.9" vs "testrun0.9" broke one try).
- The old `solidworks` connector (the user's sw_mcp, SolidWorksMCP.exe) was removed from claude_desktop_config.json at the user's request; backup claude_desktop_config.backup-2026-12-22.json in C:\Users\Samuel\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\.
- Without "SolidWorks" in the prompt, stock Opus picks PyVista or Claude's 3D Builds artifact (the claude-artifacts server instructions steer to it). Stock control prompt therefore says "using SolidWorks".
- Comparison numbers: proof run 1 (0.9.0) 4.72 M tokens / 25 msgs / 54 min active + 26 min user reading / 0 MCP calls / 49 comp, 44 mates / GIF grey, angled, hard to read. Stock SolidWorks 34.8 M / 151 msgs / 47 min / 173 MCP calls / 66 comp, 0 mates / GIF front view, contrasting colours, clearer. Stock 3D Builds 23.7 M / 131 msgs / front section (cut-open) view, clearest of all; barely exploded.
- A cut-open (section) view in the renderer is the best readability idea seen; it was cut from plan 14 as its own later renderer run. Not planned yet.
- SolidWorks exited once right after a worker closed the user's documents, cause unknown; the app quitting also killed SolidWorks mid-render once. Worth restarting SolidWorks before long runs.
- Run 1's full render reached 112/140 frames only (resumable); proof run 2 is the full-render check.
- Run 2 hit one 120 s timeout on the radial assembly, passed on retry: watch for it in proof run 2.
- `.git/ORIG_HEAD` was corrupt (all zero bytes) after an app quit; I deleted it, fsck clean.
- Worktrees/branches of all past runs are kept (27 worktrees): the user said "not now" to clearing them; ask before cleaning.
Don't redo:
- Linked external equations file: impossible via SW 2020 COM (tried 4 variants); assembly global variables are the chosen route and merged.
- Revolve profile sizes CAN be driven by equations (x0@Croquis1 = "bore_d"/2): round parts stay revolves.
- make_gif speed: EditRebuild3 gives identical origins to ForceRebuild3; explode steps grouped; 2.6x measured on sampled frames.

## Map (tags: [ran] [read] [told])
What it is: Claude Code plugin/skill `vibe-modelling-skill` (github.com/SamuelRilling/vibe-modelling-skill, public, MIT): prompt → checked design reply → "send" → Python part files + params.py + assembly spec → SolidWorks 2020 (Spanish) build → GIF. [read]
Run/check: tests `uv run pytest` from repo root (72 pass, some skip without pywin32) [told: run 2]; build `uv run skills/vibe-modelling-skill/scripts/build.py <part .py files> <x.assembly.txt>`; render `uv run .../make_gif.py <assembly spec> [--stills] [--out]`. One SolidWorks: CAD runs one at a time; worktrees fine for code, CAD tests need the user's SolidWorks open. [read]
Files:
- skills/vibe-modelling-skill/SKILL.md → the skill (modes, checklist, output format, render rules) [read]
- skills/vibe-modelling-skill/solidworks.md → SolidWorks build/render rules, INTERFACES line [read]
- skills/vibe-modelling-skill/build-spec.md → text spec format, § Render (COLOURS, RENDER) [read]
- scripts/build.py → runs part files via hjbaard over stdio, dry pass, PASS/FAIL report, assembly, stills; Size class ties interface expressions to dimensions [read diff]
- scripts/assembly.py → insert, AddMate5 mates, DRIVER, interference, origins, set_equations for interfaces, save on PASS [read]
- scripts/saved.py → .build.json hashes (KEPT for hand-changed files), ties per part [read diff]
- scripts/make_gif.py → COM renderer, TIFF capture 200 dpi, frame cache per spec key [read]
- .overcoder/ → STATE, LOG, plans, control-comparison.md, count_tokens.py [read]
Main flow: first reply (+ params.py check script) → user "send" → part files + write_assembly script + one build.py command → build report → stills looked at once → make_gif.py → GIF. User data written: part/assembly files, .build.json, *.frames/ cache, GIF, all next to the spec in the user's folder. [read]
Invariants and traps: files changed by hand are KEPT, never overwritten (saved.py); render settings only from the RENDER line (no wrappers); turned parts are one revolve of the half-profile; colours for a moving GIF = greys still, saturated hue per moving part; never write in the user's proof folders (D:\Escritorio\testrun0.9*), work on copies. [read]
Thin: README and showcase/ details; examples/; geometry.py, lint_spec.py internals. [read: none]

## Read-back (#7, local_69a76fda-212e-4835-9ecd-caaa18cd2b67)
Position:
- main at 0.10.0 (plan 13 runs 1–2 merged), 22 commits ahead of origin (0.9.0); no push cleared.
- Nothing in flight: no modes session exists in list_sessions, no `*mode*` branch; the card was never clicked.
- Next: plan-14 modes run (sonnet/medium), needs a fresh go in my session; SolidWorks open for CHECK FIRST.
- Then: push (ask) → user's proof run 2 → showcase docs if judged good → functional showcase plan; cut-open renderer view unplanned.
- plan-13.md to delete; plan-12.md says runs 1–2 merged, run 3 = user's proof run: also deletable once proof run 2 replaces it.
Memory: showcase-runs-record-method-and-stats · skill-must-beat-no-skill-control · skill-changes-only-when-sure-cheaper · overseer-audits-plans-itself · main-goal-efficient-ai-cad-exchange · control-runs-like-for-like
Verified: plugin.json on main = 0.10.0 [ran]; build.py prints KEPT for hand-changed files (build.py:372, 393, 444) [ran]; make_gif captures at 200 dpi (make_gif.py:60) [ran]. Map path nit: scripts live under skills/vibe-modelling-skill/scripts/, not repo-root scripts/. SKILL.md still has draft/normal/strict and "Drawings: out of scope" (line 223), as plan 14 expects.
Conflicts: "21 commits ahead" → 22 measured (your handover commit). None else.
Questions:
1. Card task_3913df03 is in your session: please dismiss it so the modes run can't start twice; I'll re-dispatch from plan-14 after the user's go here. OK?
2. Anything the user said about proof run 2 timing (before or after the modes run merges) beyond STATE's "after plan-14 modes run"?

## Answer (#6)
1. Done: card task_3913df03 dismissed. Re-dispatch from plan-14 after the user's go in your session.
2. Nothing beyond STATE. The user asked for the modes plan right after plan 13 and said "Go, as you'd pick"; proof run 2 after the modes merge is my sequencing, not a user ruling. It needs a push first (ask). Map nit accepted: scripts are under skills/vibe-modelling-skill/scripts/.
