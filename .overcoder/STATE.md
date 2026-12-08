# STATE — vibe-modelling-skill
Seat: #2
Goal: extend the skill to assemblies and build a single-cylinder engine showcase (parts → mated assembly → exploded view → GIF) in SolidWorks
Now:
- Skill (SKILL.md, conventions, build-spec format, examples, geometry.py + lint_spec.py, 21 tests pass) public at github.com/SamuelRilling/vibe-modelling-skill, packaged as a Claude Code plugin (MIT); installed on this machine as vibe-modelling-skill@vibe-modelling
- Skill v0.4 covers assemblies: spec section in docs/build-spec.md, SKILL.md checklist, lint accepts ASSEMBLY specs, example pivot-v1 (block + pin); 22 tests pass. README still says v0.3 / assemblies out of scope (README.md:85)
- CAD executor: hjbaard solidworks-mcp 0.22.0 registered in Claude Code (user scope) as `solidworks-hjbaard`; selftest 15/15 on SolidWorks 2020 SP0, Spanish. Old sw_mcp removed from Claude Code
- No assembly, explode or GIF work exists yet
Runs in flight:
- explode-spike · local_339c13a2-9eb3-405b-9bc5-d33c9f2f9c55 · claude/explode-spike-cf96c7 · stopped at CHECK FIRST: SolidWorks not running; waits for user to start it
Next:
- then: engine planning (new plan), only after plan-1 is merged
Decisions:
- 2026-11-01 · skill direction: portable Agent Skill + optional stdlib Python scripts; no bundled MCP; build spec is the published format · user
- 2026-11-01 · MIT license, repo public · user
- 2026-12-08 · showcase model: single-cylinder engine (≈8 parts, crank angle mate drives the motion) · user
- 2026-12-08 · executor: hjbaard/SolidWorks-MCP replaces sw_mcp · user
- 2026-12-08 · no own MCP; fill gaps (explode, GIF) with scripts · default (my verdict, user didn't object)
- 2026-12-08 · showcase/engine CAD files live in repo `showcase/` · user
- 2026-12-08 · assembly spec = separate part specs linked by shared parameters, plus ASSEMBLY/COMPONENTS/MATES/FREE/DRIVER/EXPLODE/EXPECT · default
Open:
- before announcing: re-run the 5 gate prompts against v0.3 (never done since v0.1) and add before/after evidence to README (vague prompt → spec → built part; review doc 2026-10-31 called it the credibility requirement) · blocks the Reddit posts
- user's own actions, not ours: hjbaard compatibility report (Spanish 2020), mention the skill on SolidworksMCP-python issue #207 · nothing blocked
- 52a5f40 (.overcoder/ on main) unpushed; pushing publishes it · needs the user's yes
