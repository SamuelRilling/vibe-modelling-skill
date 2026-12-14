# STATE — vibe-modelling-skill
Seat: #3
Goal: extend the skill to assemblies and build a single-cylinder engine showcase (parts → mated assembly → exploded view → GIF) in SolidWorks — done
Now:
- Plugin 0.6.2 local (0.6.0 pushed; 0.6.1 explode depth + assembly subagent, 0.6.2 joint pins as parts): display detail level, GIF as a deliverable (COLOURS/RENDER in the assembly spec), skills/vibe-modelling-skill/scripts/make_gif.py renders from the spec; showcase/radial/PROMPT.md (prompt + dissection), trials/ and final/ evidence; 40 tests
- Skill v0.5 public at github.com/SamuelRilling/vibe-modelling-skill (MIT, Claude Code plugin 0.5.1 local, 0.5.0 pushed; installed here as vibe-modelling-skill@vibe-modelling). Covers parts + assemblies: assembly template, shared interface names, frozen values after send, volume + absolute bbox in every EXPECT, delta labels edit/rebuild/add/remove, builder-handoff rules. 25 tests pass
- v0.5 proven in CAD: docs/test-run-3/ (6 specs, 5 SLDPRT, SLDASM); all part + assembly EXPECT pass, no over-definition, no interference
- Evidence: docs/test-run-2.md (6/6 gates on v0.4, 12 findings, all marked fixed in v0.5), docs/test-run-3.md (engine prompt on v0.5: lint-clean, consistent names, no correction; built in CAD 2026-12-09, all EXPECT pass)
- Showcase: showcase/engine/ — turn1–4 verbatim, specs (block v2, flywheel, 4 v1 parts, assembly v2), 6 SLDPRT + SLDASM, engine.gif (coloured, 66 frames, 1.6 MB), build-notes.md, METHOD.md (recipe, stats, fixes); README Showcase section
- showcase/explode_spike.py: explode + angle-mate stepping spike via win32com on SW 2020 (renderer now in the skill)
- CAD executor: hjbaard solidworks-mcp 0.22.0, user scope `solidworks-hjbaard`, command `~/.local/bin/solidworks-mcp.exe` (uv tool), MCP_TIMEOUT=120000 in ~/.claude/settings.json; SolidWorks 2020 SP0, Spanish
Runs in flight:
- showcase · started by the user in their own session (plan-6 run 2: prompt verbatim, user types send, no other input) · 2026-12-14
- portable · follow-up in the pre-fixes session · build-spec.md into the skill, uv-run scripts (PEP 723), README requirements, 0.6.3 · 2026-12-14 · then push; user updates the plugin and runs the showcase in an empty non-git folder
Next:
- showcase · plan-6 run 2 · after pre-fixes merges · plain Opus session, PROMPT.md prompt verbatim, user types send
- package · plan-6 run 3 · SendMessage to pre-fixes session · after showcase · push after I see the GIF · PROMPT.md to final wording ("…spark plugs and bolt heads."; fillets/chamfers and pins → left to the skill)
- open from final VERDICT.md: explode is shallow (no rule on depth); B/A2 put the whole assembly nose-up (render view could carry attitude); heads at 19–22 features; spec output folder unspecified
Decisions:
- 2026-12-09 · showcase prompt asks for the deliverables (model + GIF of it running and exploding), not a model "I can animate"; the skill renders the GIF itself · user
- 2026-12-09 · showcase 2: 5-cylinder radial engine; claim "prompt + send"; showcased session Opus main + Sonnet subagent per part (optional SKILL.md handoff line, after a pilot); plan the prompt first, no generation yet · user
- 2026-11-01 · portable Agent Skill + optional stdlib scripts; no bundled MCP; build spec is the published format · user
- 2026-11-01 · MIT license, repo public · user
- 2026-12-08 · executor: hjbaard/SolidWorks-MCP replaces sw_mcp; no own MCP, gaps filled with scripts · user / default
- 2026-12-08 · assembly = separate part specs linked by shared parameters + one assembly spec · default
- 2026-12-08 · showcase: single-cylinder engine, files in repo showcase/; user added flywheel + fins via a change turn · user
- 2026-12-08 · lessons go into the skill as rules, never as incident stories · user
- 2026-12-08 · push to origin/main cleared for plan 3 · user
Open:
- user's own actions: Reddit posts; hjbaard compatibility report (Spanish 2020); mention on SolidworksMCP-python issue #207
- idle run sessions + worktrees (explode-spike, skill-assemblies, engine-spec, engine-parts, engine-assembly-gif ×2, skill-v05, gif-colour): user said "not now" to archiving
- investigation-v05.md: 9 items (top: specs use constructs the MCP cannot build, builder-dependent feature counts, lint gaps) · separate plan after showcase prompt
- GIF v2: flatter shading, fins and edges faint through the glass block; soft glass edges in spin · user judges
