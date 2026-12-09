# STATE — vibe-modelling-skill
Seat: #3
Goal: extend the skill to assemblies and build a single-cylinder engine showcase (parts → mated assembly → exploded view → GIF) in SolidWorks — done
Now:
- Skill v0.5 public at github.com/SamuelRilling/vibe-modelling-skill (MIT, Claude Code plugin 0.5.0; installed here as vibe-modelling-skill@vibe-modelling). Covers parts + assemblies: assembly template, shared interface names, frozen values after send, volume + absolute bbox in every EXPECT, delta labels edit/rebuild/add/remove, builder-handoff rules. 25 tests pass
- v0.5 proven in CAD: docs/test-run-3/ (6 specs, 5 SLDPRT, SLDASM); all part + assembly EXPECT pass, no over-definition, no interference
- Evidence: docs/test-run-2.md (6/6 gates on v0.4, 12 findings, all marked fixed in v0.5), docs/test-run-3.md (engine prompt on v0.5: lint-clean, consistent names, no correction; built in CAD 2026-12-09, all EXPECT pass)
- Showcase: showcase/engine/ — turn1–4 verbatim, specs (block v2, flywheel, 4 v1 parts, assembly v2), 6 SLDPRT + SLDASM, engine.gif (coloured, 66 frames, 1.6 MB), build-notes.md, METHOD.md (recipe, stats, fixes); README Showcase section
- showcase/explode_spike.py + showcase/make_gif.py: explode + angle-mate stepping via win32com on SW 2020
- CAD executor: hjbaard solidworks-mcp 0.22.0, user scope `solidworks-hjbaard`, command `~/.local/bin/solidworks-mcp.exe` (uv tool), MCP_TIMEOUT=120000 in ~/.claude/settings.json; SolidWorks 2020 SP0, Spanish
Runs in flight: none
Next: none planned
Decisions:
- 2026-11-01 · portable Agent Skill + optional stdlib scripts; no bundled MCP; build spec is the published format · user
- 2026-11-01 · MIT license, repo public · user
- 2026-12-08 · executor: hjbaard/SolidWorks-MCP replaces sw_mcp; no own MCP, gaps filled with scripts · user / default
- 2026-12-08 · assembly = separate part specs linked by shared parameters + one assembly spec · default
- 2026-12-08 · showcase: single-cylinder engine, files in repo showcase/; user added flywheel + fins via a change turn · user
- 2026-12-08 · lessons go into the skill as rules, never as incident stories · user
- 2026-12-08 · push to origin/main cleared for plan 3 · user
Open:
- lint warns "unused" for a parameter used after a range (`x 0..piston_d/2`) · test-run-3 finding 1, cosmetic
- assembly specs reference axes the part specs never name ("Pin body axis", "Pin hole axis"); builder resolved them to cylinders · candidate SKILL.md rule
- GIF: ground shadow streaks under the flywheel; colours restrained · user judges before posting
- user's own actions: Reddit posts; hjbaard compatibility report (Spanish 2020); mention on SolidworksMCP-python issue #207
- idle run sessions + worktrees (explode-spike, skill-assemblies, engine-spec, engine-parts, engine-assembly-gif ×2, skill-v05, gif-colour): user said "not now" to archiving
