# STATE — vibe-modelling-skill
Seat: #2
Goal: extend the skill to assemblies and build a single-cylinder engine showcase (parts → mated assembly → exploded view → GIF) in SolidWorks
Now:
- Skill (SKILL.md, conventions, build-spec format, examples, geometry.py + lint_spec.py, 21 tests pass) public at github.com/SamuelRilling/vibe-modelling-skill, packaged as a Claude Code plugin (MIT); installed on this machine as vibe-modelling-skill@vibe-modelling
- Skill v0.4 covers assemblies: spec section in docs/build-spec.md, SKILL.md checklist, lint accepts ASSEMBLY specs, example pivot-v1 (block + pin); 22 tests pass. README still says v0.3 / assemblies out of scope (README.md:85)
- CAD executor: hjbaard solidworks-mcp 0.22.0 registered in Claude Code (user scope) as `solidworks-hjbaard`, command = installed `~/.local/bin/solidworks-mcp.exe` (uv tool, since 2026-12-08), MCP_TIMEOUT=120000 in ~/.claude/settings.json; selftest 15/15 on SolidWorks 2020 SP0, Spanish. Old sw_mcp removed from Claude Code
- Engine specs (skill-only subagent; after user change: block v2 finned, flywheel v1, assembly v2; 6 parts) in showcase/engine/specs, lint clean, volumes verified; turn1.md/turn2.md verbatim. Gate tests v0.4: 6/6 pass, 9 skill findings in docs/test-run-2.md
- Engine parts built in SW: 6 SLDPRT in showcase/engine, all bbox/volume match spec; 9 MCP-limit deviations, 0 spec errors (build-notes.md)
- Engine assembly v2 (6 parts, 11 mates, EXPECT exact) + showcase/engine/engine.gif (66 frames, 2.3 MB) + README Showcase section + METHOD.md (recipe, stats, fixes)
- Explode + motion through the API proven on SW 2020: showcase/explode_spike.py (block + pin); explode steps, editable step distance and steppable angle mate all work; calls listed in commit b3feb55. No GIF yet
Runs in flight: none
Next:
- user watches showcase/engine/engine.gif (plan 2's last done check); visual polish (colours) is the user's call
Decisions:
- 2026-11-01 · skill direction: portable Agent Skill + optional stdlib Python scripts; no bundled MCP; build spec is the published format · user
- 2026-11-01 · MIT license, repo public · user
- 2026-12-08 · showcase model: single-cylinder engine (≈8 parts, crank angle mate drives the motion) · user
- 2026-12-08 · executor: hjbaard/SolidWorks-MCP replaces sw_mcp · user
- 2026-12-08 · no own MCP; fill gaps (explode, GIF) with scripts · default (my verdict, user didn't object)
- 2026-12-08 · Q1 answered: flywheel + cooling fins added via a skill change turn · user
- 2026-12-08 · plan 2 cleared (runs 1–3); Q1 = user reviews turn-1 reply · user
- 2026-12-08 · showcase/engine CAD files live in repo `showcase/` · user
- 2026-12-08 · assembly spec = separate part specs linked by shared parameters, plus ASSEMBLY/COMPONENTS/MATES/FREE/DRIVER/EXPLODE/EXPECT · default
Open:
- after plan 2: if good → method + stats doc in showcase/ (prompts, briefs, tokens, minutes, files); if poor → orchestration review · user asked 2026-12-08
- skill fixes from test-run-2 findings (esp. 1 shared names, 2 volume in EXPECT, 3 lint trig, 10 delta EXPECT) · not planned yet
- user's own actions, not ours: hjbaard compatibility report (Spanish 2020), mention the skill on SolidworksMCP-python issue #207 · nothing blocked
- 52a5f40 (.overcoder/ on main) unpushed; pushing publishes it · needs the user's yes
