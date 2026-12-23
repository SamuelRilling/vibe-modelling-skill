# STATE — vibe-modelling-skill
Seat: #7
Goal: the most efficient exchange between the AI and the CAD program (user, 2026-12-21: the skill's main goal): fewest exchanges per finished design. Measured against stock on the radial prompt: a considerably better result (no stops, no clashes, a working mechanism, at least stock's detail) at or below 29.1 M tokens
Now:
- Main holds 0.12.0 (plan 15: drawing PDFs with dimensions, RENDER section = cut-open turn; pushed 2026-12-22); 0.11.0 pushed (plan 14: modes default/refine/full + extras menu; plan 13: GIF look + 2.6x render, assembly global variables), pushed 2026-12-22 with README updated (user runs the two plugin update commands before proof run 2)
- 0.9.0 (plan 12 runs 1–2) pushed 2026-12-21 (the user's plugin stays on 0.8.2 until they run the two update commands): one command, scripts/build.py, builds and checks the changed parts, then the assembly (mates, interference and origins at every EXPECT angle), then the stills. 11/11 parts at 1.76 M tokens; radial 46 components / 41 mates PASS in 125 s, 4:38 with stills; files changed by hand are kept (.build.json)
- ab-measure (0.8.0 handoff, run-3 specs): master-rod 0.23×, head 0.47×, assembly 2.51 M vs 13.8 M (0.18×); projection 16.0 M ≤ 23 M gate PASS (main 7 M still an estimate); front-case FAILed first try (circular pattern about Y needs center_x/y_mm; builder stopped per rule); app runs subagents in background regardless of the foreground rule; GIF ..\ab-measure 0.8\radial5-engine-v1.gif (closed engine: run-3 spec used cutaway, no translucency); .overcoder/ab-measure.md
- Skill 0.8.0 merged on main, unpushed (plan 11 run 1): generic SKILL.md + solidworks.md (SolidWorks/Claude Code handoff), cutaway/orbit/preview removed, plugin source = skill folder (root SKILL.md loads as one skill, docs-confirmed + isolated install), README 3 install forms; 41 tests
- Plugin 0.7.0 pushed (plan 10 runs 1–2): lean handoff (select: tools, one-line PASS, PLACED static parts), geometry.py profile, render resumable + ~3× faster, cutaway/orbit/preview; 42 tests
- Plugin 0.6.4 pushed (0.6.1 explode depth + assembly subagent, 0.6.2 joint pins as parts, 0.6.3 runs from any folder: build-spec.md in the skill, scripts via uv run, 0.6.4 sweep checks on written specs + make_gif dynamic COM, 200 dpi TIFF capture, angle wrap): display detail level, GIF as a deliverable (COLOURS/RENDER in the assembly spec), skills/vibe-modelling-skill/scripts/make_gif.py renders from the spec; showcase/radial/PROMPT.md (prompt + dissection), trials/ and final/ evidence; 40 tests
- Skill v0.5 public at github.com/SamuelRilling/vibe-modelling-skill (MIT, Claude Code plugin 0.5.1 local, 0.5.0 pushed; installed here as vibe-modelling-skill@vibe-modelling). Covers parts + assemblies: assembly template, shared interface names, frozen values after send, volume + absolute bbox in every EXPECT, delta labels edit/rebuild/add/remove, builder-handoff rules. 25 tests pass
- v0.5 proven in CAD: docs/test-run-3/ (6 specs, 5 SLDPRT, SLDASM); all part + assembly EXPECT pass, no over-definition, no interference
- Evidence: docs/test-run-2.md (6/6 gates on v0.4, 12 findings, all marked fixed in v0.5), docs/test-run-3.md (engine prompt on v0.5: lint-clean, consistent names, no correction; built in CAD 2026-12-09, all EXPECT pass)
- Showcase 1: showcase/engine/ — turn1–4 verbatim, specs (block v2, flywheel, 4 v1 parts, assembly v2), 6 SLDPRT + SLDASM, engine.gif (coloured, 66 frames, 1.6 MB), build-notes.md, METHOD.md (recipe, stats, fixes); README Showcase section
- CAD executor: hjbaard solidworks-mcp 0.22.0, user scope `solidworks-hjbaard`, command `~/.local/bin/solidworks-mcp.exe` (uv tool), MCP_TIMEOUT=120000 in ~/.claude/settings.json; SolidWorks 2020 SP0, Spanish
- Radial showcase done: showcase/radial/ (build/, METHOD.md, stats.md/.py, PROMPT.md final), README opens with its GIF
- Control run (stock Opus, no skill, 2026-12-15): 46.5 min / 29.1 M tokens / $11.60 vs skill ~122 min / 63.5 M / $20.63 (API list equivalent); better look, but 0 mates (static pose, motion only in its own Python), collisions left; .overcoder/control-comparison.md
- Cost investigation: docs/investigation-cost.md: about half the gap is waste (orchestration at large context, static parts mated, 47 k unused tool schemas per builder call, render); option A lean orchestrated recommended
- docs/study-optimal-skill.md: every upgrade with ponytail verdict, prices for options A–E; lean A est. ~$10 / ~25 M / 50–60 min, cheaper still with a Sonnet main or Haiku builders (both need tests; option C needs a stock Sonnet baseline); option B (single agent) dropped
- 0.8.0 + sw-fixes pushed to origin/main 2026-12-18; user runs claude plugin marketplace update + plugin update before run 3 (cache was 0.7.0)
Runs in flight:
- none (branch claude/gif-iso-build-fixes-5b9745 unmerged: build fixes 9fda226 + materials 46ff7f0 keep; GIF commits f0dc2eb, 8703f97 rejected)
Next:
- proof run DONE 2026-12-21 (D:\Escritorio\testrun0.9, Opus): 4.72 M tokens / 25 msgs vs stock 29.1 M / 139; 0 MCP calls, build.py once: 14 parts + 49 comp/44 mates PASS first try in 17 min; render 20 min (own 400 dpi wrapper); GIF readable but low-contrast grey · user judges; lean stock control 2026-12-22 (Testrun0.9 stocksw, prompt + "using SolidWorks", hjbaard MCP): 34.8 M / 151 msgs / 47 min / 173 MCP calls, 66 comp, 0 mates (poses from own Python), GIF 600 px front view with contrasting colours reads better; if good: showcase PROMPT/README/METHOD (cleared in plan-12), then plan for faster render + global variables
- proof run 2 DONE 2026-12-22 (0.12.0, testrun10.0skill): 10.44 M / 53 msgs / 45 min; PASS after 3 fix rounds (3.42 M); GIF REJECTED by user (front view + flat cut + saturated colours = toy look; explode hides most parts; isometric was better) → plan-16 run: 0.13 GIF (isometric, muted, iso section, per-frame crop) ALSO REJECTED (jump into explode, no transparency/cut to see inside) → .overcoder/gif-audit.md, no plan yet; showcase docs and functional showcase on hold until a GIF passes
- plan-13 runs 1–2 merged (0.10.0: GIF look + 2.6x render, assembly global variables); proof run 2 by user next (pushed)
- functional showcase ON HOLD until after proof run 2: linear stage (too bland vs radial) or 3D printer (needs multi-driver + rack-and-pinion/belt mate run first); screw mate + bought-part simplified models go with it
Decisions:
- 2026-12-23 · 0.13 GIF rejected; audit the GIF code for bloat vs the stock renderer before any more patches; findings first, plan after the user reads them · user
- 2026-12-23 · proof run 2 GIF rejected: isometric view, muted colours, explode must show every part; functional showcase on hold until a GIF passes · user
- 2026-12-22 · functional showcase (linear stage or 3D printer) on hold until after proof run 2; plan 15 reduced to drawings + section · user
- 2026-12-22 · plan-14 rev 2 go (seat #7): modes, extras menu, notes as # why comments · user
- 2026-12-22 · run 2 route: interface sizes as assembly global variables driving part dimensions; linked equations file dropped (SW 2020 COM cannot link); fallback = no global variables · user
- 2026-12-22 · plan-14 go: three modes, draft folded into default, menu of extras that build today · user
- 2026-12-22 · plan-13 go: runs 1–2 and merges; global variables for the named interfaces only · user
- 2026-12-21 · push of main (0.9.0) to origin cleared and done · user
- 2026-12-21 · plan-12 rev 5: run 2 and its merge cleared · user
- 2026-12-21 · plan-12 rev 4: runs 1 and 2 cleared, in series; faster render and SolidWorks global variables only after the proof run · user
- 2026-12-21 · from the next prime on, every CAD run uses the user's leaner session (unneeded plugins off); compare with stock on messages and CAD exchanges too · user
- 2026-12-21 · with SolidWorks connected, the Python part file replaces the text part spec; text specs stay for other CAD programs and on request (changes the 2026-11-01 ruling) · user
- 2026-12-21 · main goal of the skill: AI–CAD communication as efficient as possible · user
- 2026-12-21 · focus moves from token cost to results and reliability: any cost at or below stock is fine if the result is considerably better; 0.8.2 GIF judged good · user
- 2026-12-18 · general version = README row: copy the skill folder without solidworks.md and make_gif.py; no zip, no second folder · user
- 2026-12-18 · release = 3 forms: SolidWorks skill, harness-agnostic, is the main release (repo mainly the skill, easy install on any harness); Claude Code plugin in the marketplace as a convenience, shipping only the skill if results are equal; a general version (no SolidWorks MCP, not a plugin) holding the rules that aren't SolidWorks-specific, for other AI CAD integrations · user
- 2026-12-18 · separate-pins rule (0.6.2) dropped from the skill; the radial test prompt asks for pins as separate parts · user
- 2026-12-18 · full skill run only when measured sure to beat stock tokens; deleting features at quality cost is OK; no changes tuned to the example; GIF must not look worse than 0.6.4 · user
- 2026-12-15 · run 3 on Opus main (Sonnet pair only after it passes); radial prompt reused for measurement; a second, functional showcase planned after run 3 · user
- 2026-12-15 · no time gate: time is compared with stock only; push after runs 1–2 merged; plan-10 rev 2 go · user
- 2026-12-15 · no build runs re-planned until the user picks upgrades; a run that probably uses more tokens than stock is dropped · user
- 2026-12-15 · the skill must beat or match a no-skill control on cost; lean orchestrated (option A) first, single agent only if A misses on time · user / default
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
- checkpoint 3 RESULT 2026-12-20: GIF radial5-engine-v2.gif delivered · total 30.16 M vs stock 29.1 / gate 23 → MISS (+4% vs stock) · main 9.94 (reply 0.93, build 5.81/28 msgs, flat+render 3.20) · parts 8.86 (proj 6.5) · assembly 8.27/52 msgs/159 calls (proj 2.5; run 2: 15 msgs/242 calls) · flat fix 3.09 · without the blocker ≈ 23.9 · active ≈ 1 h · user: GIF looks good · causes and fixes in plan-12
- user's own actions: Reddit posts; hjbaard compatibility report (Spanish 2020); mention on SolidworksMCP-python issue #207
- idle run sessions + worktrees (explode-spike, skill-assemblies, engine-spec, engine-parts, engine-assembly-gif ×2, skill-v05, gif-colour, now also cad-script and assembly-script): user said "not now" to archiving
- investigation-v05.md: 9 items (top: specs use constructs the MCP cannot build, builder-dependent feature counts, lint gaps) · separate plan after showcase prompt
- GIF v2: flatter shading, fins and edges faint through the glass block; soft glass edges in spin · user judges
