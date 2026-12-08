# STATE — vibe-modelling-skill
Seat: #2
Goal: extend the skill to assemblies and build a single-cylinder engine showcase (parts → mated assembly → exploded view → GIF) in SolidWorks
Now:
- Skill v0.3 (SKILL.md, conventions, build-spec format, examples, geometry.py + lint_spec.py, 21 tests pass) public at github.com/SamuelRilling/vibe-modelling-skill, packaged as a Claude Code plugin (MIT); installed on this machine as vibe-modelling-skill@vibe-modelling
- Skill covers single parts only; assemblies are listed as out of scope in SKILL.md "Ceiling"
- CAD executor: hjbaard solidworks-mcp 0.22.0 registered in Claude Code (user scope) as `solidworks-hjbaard`; selftest 15/15 on SolidWorks 2020 SP0, Spanish. Old sw_mcp removed from Claude Code
- No assembly, explode or GIF work exists yet
Runs in flight: none
Next:
- plan-1 run 1 · explode-spike · sonnet/medium · on go · done when a 2-part assembly gets an exploded view through the API and edit-step-distance is answered yes/no
- plan-1 run 2 · skill-assemblies · sonnet/medium · on go, parallel with 1 · done when build-spec assembly section + SKILL.md checklist land and tests pass
- then: engine planning (new plan), only after plan-1 is merged
Decisions:
- 2026-11-01 · skill direction: portable Agent Skill + optional stdlib Python scripts; no bundled MCP; build spec is the published format · user
- 2026-11-01 · MIT license, repo public · user
- 2026-12-08 · showcase model: single-cylinder engine (≈8 parts, crank angle mate drives the motion) · user
- 2026-12-08 · executor: hjbaard/SolidWorks-MCP replaces sw_mcp · user
- 2026-12-08 · no own MCP; fill gaps (explode, GIF) with scripts · default (my verdict, user didn't object)
- 2026-12-08 · assembly spec = separate part specs linked by shared parameters, plus ASSEMBLY/COMPONENTS/MATES/FREE/DRIVER/EXPLODE/EXPECT · default
Open:
- plan-1 needs the user's go · blocks runs 1 and 2
- where engine CAD files live (repo showcase/ folder vs parent folder outside git) · blocks engine plan and run 1's PNG path
- before announcing: re-run the 5 gate prompts against v0.3 (never done since v0.1) and add before/after evidence to README (vague prompt → spec → built part; review doc 2026-10-31 called it the credibility requirement) · blocks the Reddit posts
- user's own actions, not ours: hjbaard compatibility report (Spanish 2020), mention the skill on SolidworksMCP-python issue #207 · nothing blocked
- 52a5f40 (.overcoder/ on main) unpushed; pushing publishes it · needs the user's yes
