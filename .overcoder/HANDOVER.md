# HANDOVER · 2026-12-08 · local_b1245981-a123-47f9-9bca-6ffd98aeb93f
Successor: #2
Plans: .overcoder/plan-1.md (proposed, not approved)
In flight: none
Next action: present plan-1 to the user and wait for their go; nothing is cleared.
Pending: plan-1 run 1 explode-spike, run 2 skill-assemblies (parallel); then a new plan for the engine itself.
Waiting on the user: where the engine's CAD files live: I'd pick a `showcase/engine/` folder in this repo, so worktrees and git cover them (SLDPRT files are binary, a few MB). The old test parts sit in the parent folder, outside git.
Cleared by the user: none. "Engine accepted as the model" and "install hjbaard" were rulings, not clearance for any run.
Only in my context:
- The user's process: plan → run through ponytail → verdict → their go. They asked for that explicitly for this phase; the skill already enforces it.
- The user wants the engine's planning phase to start only after the skill extension and MCP are settled ("once everything else is settled").
- Showcase end goal: a GIF for Reddit posts (r/SolidWorks, r/ClaudeAI, r/mcp …). Post drafts were given in chat, not saved; nothing is posted.
- hjbaard tools load only in sessions started after 2026-12-08 ~11:40; this outgoing session never had them, so nothing has been built with them yet.
- SolidWorks was started by me (PID 6288) and is still open; the server attaches to a running instance and never launches one.
- Tension: andrewbartels1/SolidworksMCP-python has a native explode tool but is untested on 2020; it was not installed. Its issue #207 asks for skills that improve agent results: a good place to mention this skill later (the user posts, not us).
- hjbaard asks for a compatibility report; Spanish 2020 isn't in its list. Filing it is the user's call; selftest output is in this session's transcript.
- Repo is public: committing .overcoder/ to main publishes it on the next push. Ask before pushing.
- Gate tests (5 prompts) were never re-run against v0.2/v0.3; worth one run before announcing.
Don't redo:
- MCP search: ~10 SolidWorks MCPs compared 2026-12-08; hjbaard chosen (only one confirmed on 2020; 15/15 selftest on this machine, Spanish).
- Own MCP: rejected; don't re-evaluate unless the explode spike fails and no script fixes it.
- sw_mcp: retired. Its fixes are committed locally in D:\Coding Projects\sw_mcp (0400ebf, bb6df18, 915bc7f), not pushed (origin is tylerstoltz's repo).
- Pillow 10.4, ffmpeg and uv are installed; no new dependency needed for the GIF.

## Map (max 40 lines; tag every claim [ran] [read] or [told] — told = relayed, unchecked)
What it is: a portable Agent Skill (SKILL.md + optional stdlib Python scripts) that turns vague CAD part requests into a complete build spec, then hands it to a CAD agent. User: the repo owner, a SolidWorks user on Windows 10, Spanish locale. [read]
Run/check: `python -m unittest discover -s tests` (21 tests, <1 s) [ran]; `claude plugin validate . --strict` [ran]; `uvx solidworks-mcp --selftest` with SolidWorks open (~2 min) [ran]. SolidWorks is one instance per machine: runs that drive it can't run in parallel with each other. [told by hjbaard README]
Files:
- skills/vibe-modelling-skill/SKILL.md → the skill; Conventions and Ceiling sections are where assembly rules go [read]
- skills/vibe-modelling-skill/scripts/geometry.py → bolt circle, edge, wall, plate/revolve bbox+volume [read]
- skills/vibe-modelling-skill/scripts/lint_spec.py → spec format checker; FULL_HEADERS / DELTA_HEADERS tuples decide required lines [read]
- docs/build-spec.md → the handoff format; assembly section goes here [read]
- docs/conventions.md → why orientation/origin/interface rules exist [read]
- examples/*.txt → specs that the lint tests require to be clean [read]
- tests/ → test_geometry.py, test_lint_spec.py [read]
- .claude-plugin/ → plugin.json (version 0.3.0; bump it or users never get updates), marketplace.json [read]
Main flow: user prompt → skill fills checklist, proposes values → "Send now or change anything?" → build spec (text) → CAD agent via MCP builds it → checks EXPECT (bbox, counts, volume). No user data is written except CAD files the agent saves. [read]
Invariants and traps:
- Build spec names planes by role (top/front/right), never localized ("Planta"); lint flags Spanish plane names on purpose. [read]
- SolidWorks is Y-up: top-plane normal = +Y; sketch y on the top plane maps to model −Z. [ran]
- Origin sits on the mating interface face, not mid-thickness, so iterations grow away from it. [read]
- tests/test_lint_spec.py asserts every examples/*.txt is lint-clean: a new example must pass, or the lint must learn its headers. [read]
Thin: hjbaard's tool list beyond the README tables (no explode tool seen) [read]; the SolidWorks 2020 exploded-view API (AddExplodeStep variants) is unverified.
