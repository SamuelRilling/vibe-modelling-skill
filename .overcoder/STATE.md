# STATE — vibe-modelling-skill
Seat: #9
Goal: the most efficient exchange between the AI and the CAD program (user, 2026-12-21: the skill's main goal): fewest exchanges per finished design. Measured against stock on the radial prompt: a considerably better result (no stops, no clashes, a working mechanism, at least stock's detail) at or below 29.1 M tokens
Now:
- Main holds 0.13.0, pushed 2026-12-23: the one build.py command ends with the GIF in SolidWorks' own look (see-through while moving, fade, camera move, explode) + stills sheet; RENDER = file, view, turn; look rules universal; build fixes for mates and materials
- 0.9.0 (plan 12 runs 1–2) pushed 2026-12-21: one command, scripts/build.py, builds and checks the changed parts, then the assembly (mates, interference and origins at every EXPECT angle), then the stills. 11/11 parts at 1.76 M tokens; radial 46 components / 41 mates PASS in 125 s, 4:38 with stills; files changed by hand are kept (.build.json)
- Skill public at github.com/SamuelRilling/vibe-modelling-skill (MIT, also a Claude Code plugin; installed here as vibe-modelling-skill@vibe-modelling). Covers parts + assemblies: assembly template, shared interface names, frozen values after send, volume + absolute bbox in every EXPECT, delta labels edit/rebuild/add/remove, builder-handoff rules. 81 tests pass, none skipped, with `uv run --with pytest --with pywin32 --with pillow --with mcp --with jsonschema pytest` (plain `--with pytest` silently skips most)
- Showcase 1: showcase/engine/ — turn1–4 verbatim, specs (block v2, flywheel, 4 v1 parts, assembly v2), 6 SLDPRT + SLDASM, engine.gif (coloured, 66 frames, 1.6 MB), build-notes.md, METHOD.md (recipe, stats, fixes); README Showcase section
- CAD executor: hjbaard solidworks-mcp 0.22.0, user scope `solidworks-hjbaard`, command `~/.local/bin/solidworks-mcp.exe` (uv tool), MCP_TIMEOUT=120000 in ~/.claude/settings.json; SolidWorks 2020 SP0, Spanish
- Radial showcase done: showcase/radial/ (build/, METHOD.md, stats.md/.py, PROMPT.md final), README opens with its GIF
- Control run (stock Opus, no skill, 2026-12-15): 46.5 min / 29.1 M tokens / $11.60 vs skill ~122 min / 63.5 M / $20.63 (API list equivalent); better look, but 0 mates (static pose, motion only in its own Python), collisions left; .overcoder/control-comparison.md
- Cost investigation: docs/investigation-cost.md: about half the gap is waste (orchestration at large context, static parts mated, 47 k unused tool schemas per builder call, render); option A lean orchestrated recommended
- docs/study-optimal-skill.md: every upgrade with ponytail verdict, prices for options A–E; lean A est. ~$10 / ~25 M / 50–60 min, cheaper still with a Sonnet main or Haiku builders (both need tests; option C needs a stock Sonnet baseline); option B (single agent) dropped
Runs in flight:
- none
Next:
- proof run 3 DONE 2026-12-25 (0.13.0, D:\Escritorio\testrun_0.13_skill, Opus 5.5, prompt of run 2): 9.51 M / 52 msgs / 57 min active (union of its two session records); 40 comp / 26 mates PASS after 1 fix round; GIF 117 frames 12.2 MB, pistons hardly visible (barrels only 0.7 transparent, propeller flange and dark see-through parts in front) · user judges the GIF
  - full audit with proven causes and fixes: .overcoder/final-audit.md (2026-12-25); next: plan 18 after the user reads the summary
  - causes, none fixed: solidworks.md offers `201.0-T6 Insulated Mold Casting (SS)`, which make_gif cannot colour (stop + rebuild, 20 msgs / 3.4 M with the finish); barrels mated to the pistons got dragged, not caught by the check of plan 17 step 0 (same fault as run 2); ~9 msgs / ~1.4 M reading the skill's scripts; part builds slower than run 2 (11 min vs 4), cause unknown. Compare: stock SolidWorks 34.8 M / 150 / 46 min 38 s / 66 comp / 0 mates; run 1 4.72 M / 25; run 2 10.44 M / 53 / 43 min 49 s
  - state with the result: stock's prompt says "using SolidWorks" and adds "The wrist and knuckle pins are separate parts."; stock and run 2 ran on claude-opus-5-5
- showcase docs · after the user accepts a GIF for it · needs a plan and go: README opening (GIF, numbers), README Status still v0.11 and its test command skips most tests, showcase/radial METHOD.md + PROMPT.md; GIF weight open (new radial GIF 13.8 MB, README's now 4.9 MB). 0.13.0 radial GIF copy: `C:\Users\Samuel\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_750dae3c-1089-4718-90a1-dfa3c5100a56\gif-stock-look\`
- functional showcase · after the docs: linear stage (too bland vs radial) or 3D printer (needs multi-driver + rack-and-pinion/belt mate run first); screw mate + bought-part simplified models go with it; renderer untried on a long wide model, a static assembly and bought parts
Decisions:
- 2026-12-23 · 0.13.0 GIF look accepted, push cleared and done; run times always leave out time idle because of the user · user
- 2026-12-23 · plan-17 rev 3 go: the GIF is universal, no camera, colour or explode rule for one kind of product; same-for-all choices fixed in the renderer, the rest chosen per design without extra scanning · user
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
- idle run sessions + worktrees (explode-spike, skill-assemblies, engine-spec, engine-parts, engine-assembly-gif ×2, skill-v05, gif-colour, now also cad-script and assembly-script, gif-iso-build-fixes, gif-stock-look): user said "not now" to archiving
- investigation-v05.md: 9 items (top: specs use constructs the MCP cannot build, builder-dependent feature counts, lint gaps) · separate plan after showcase prompt
