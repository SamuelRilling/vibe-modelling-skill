# LOG
2026-11-01 · v0.1 skill + research · opus (inline) · SKILL.md, prompt-research.md · 7d545e9
2026-11-01 · test run 1 · sonnet subagents · 5 gate tests pass; 5 fixes found · 2d689a0
2026-11-01 · v0.2 fixes · opus (inline) · fixes applied · 9718e0f
2026-11-01 · SolidWorks builds · opus (inline, sw_mcp) · bushing + plate match EXPECT volumes · 8ad1e6f
2026-11-02 · conventions + README · opus (inline) · orientation/origin/iteration rules · e696c07, 0c4adfe
2026-11-02 · v0.3 portable skill · opus (inline) · build-spec doc, examples, geometry.py, lint_spec.py, plugin, public repo · 74ce9d6..2457993
2026-11-02 · README install guide · opus (inline) · d8e6f4d
2026-12-08 · executor switch · opus (inline) · hjbaard solidworks-mcp installed, selftest 15/15, sw_mcp removed · no repo change
2026-12-08 · skill-assemblies · sonnet/medium · assembly spec format, checklist, lint, pivot example, v0.4.0 · f37b43d
2026-12-08 · explode-spike · sonnet/medium · explode, step distance, angle mate all yes via win32com · merged after b3feb55
2026-12-08 · engine-spec · sonnet/medium + 6 sonnet subagents · gate tests 6/6, engine specs v1 (1 correction round) · 8.5 min wall, worker ctx 215k, subagents ~430k, 5h plan 39→62 %, 9 files · c5d91c4
2026-12-08 · engine-spec round 2 · sonnet + 1 resumed subagent · flywheel + fins change turn, specs v2 · ~4 min, subagent 91k, 5h plan 62→71 %, 7 files · 024301f
2026-12-08 · engine-parts · sonnet/medium · 6/6 parts geometry exact; 2 feature counts +1 (MCP limits) · 114 turns, ctx 195k, 5h plan 71→88 % (incl. MCP reconnect stall), 7 files · 8557c94
2026-12-08 · engine-assembly-gif (1st) · sonnet/medium · stopped at CHECK FIRST, MCP connect timeout · no commits
2026-12-08 · engine-assembly-gif (2nd) · sonnet/medium · assembly EXPECT exact, GIF 2.3 MB, README showcase · 11 min, ~35 turns, ctx 184k · 7d7d207
2026-12-08 · skill-v05 · sonnet/medium + 1 subagent · findings 1–12 + run lessons as SKILL.md rules, lint math fns + volume error, docs, 0.5.0; clean-room engine re-run passes w/o correction · a282f55
2026-12-08 · gif-colour · sonnet/medium · per-part colours in make_gif.py, GIF 1.6 MB · 9db694f
2026-12-09 · v05-parts · sonnet/medium · test-run-3 specs recovered verbatim, 5 parts built, all EXPECT pass, 0 spec errors · ~6 min, 72 turns, ctx 155k, 5h plan +5 · 07aae36
2026-12-09 · v05-assembly · sonnet/medium · test-run-3 assembly: 11 mates (10 + DRIVER), no over-definition, no interference, piston Y exact; finding 2 closed · 44 turns, ctx 148k, 5h plan 5→13 % for both runs · merged after 4b1efa3
2026-12-09 · skill-v051 · sonnet/medium · mate-reference rule (SKILL.md + build-spec.md), lint range fix + 1 test, plugin 0.5.1 · merged after c39cbf3
2026-12-09 · gif-look · opus/high · GIF re-rendered (palette, no shadows, framing, white scene; colours + explode in gif.json, 2.8 MB) + docs/investigation-v05.md (9 items, capability map) · ~60 min, 141 turns (budget 50), ctx ~200k · merged after 2cde1a1
2026-12-09 · subagent-pilot · sonnet/medium · piston + wrist-pin each built by a Sonnet subagent: 4/5 EXPECT each, both misses spec-vs-MCP (feature count, revolve axis Y); handoff rule proposed · first try blocked by auto mode (brief vs worker 'no sub-agents'), user approved · merged after eb89473
2026-12-09 · prompt-trials · opus/high + opus subagents · 5 first replies, V3/V3b specs (24/24 lint clean), ANALYSIS.md: ideal reply, 11 skill weaknesses, prompt lessons · ~1M tokens, hit the 5-hour limit once (resumed) · merged after 647272d
2026-12-09 · skill-tune · opus/high (follow-up in prompt-trials) · SKILL.md v0.6.0: display detail level, sweep + host checks, one-way specs, revolve parts vertical, pattern #k refs, per-part subagent handoff, GIF as deliverable (COLOURS/RENDER in build-spec.md); final runs B + A2 meet the 6-property bar (A missed property 6 → one tune); PROMPT.md + README link · prompt changed mid-run on user feedback (ask for the GIF, not 'I can animate') · merged after 042b3f7
2026-12-09 · gif-skill · opus/high · showcase/make_gif.py → skills/.../scripts/make_gif.py reading the assembly spec; lint knows COLOURS/RENDER/outward along; test-run-3 GIF from spec alone (156 frames, 3.5 MB); 40 tests · outward-along proven in CAD only on an upright axis · merged after 14ac088
2026-12-10 · pre-fixes · sonnet/medium + 1 opus subagent · 0.6.1: rendered explode moves every non-ground instance (reverse assembly order, clear of neighbours); assembly built by its own subagent; c-reply explode has 11 steps, all out · merged after c9e1b82
- 2026-12-14 · pin-rule · sonnet follow-up in pre-fixes session · joint pins are separate parts at display detail or with an EXPLODE; 0.6.2; pytest 40, lint 0/0, validate ok; reply check skipped (user) · merged
- 2026-12-14 · portable · sonnet follow-up in pre-fixes session · build-spec.md moved into the skill, PEP 723 + uv run for scripts, README requirements, 3 links fixed; 0.6.3; pytest 40, lint 0/0, validate ok, links resolve · merged, pushed
- 2026-12-14 · showcase first reply (user's session, 0.6.3 from plugin cache, empty folder) · pin rule holds: knuckle and wrist pins are parts, explode them before pistons/rods · 47 components, 104 mates, 11 part types, 11-step explode · weak: master-rod shank and crank web pass through the see-through case wall in the explode; nose-up attitude again (offers a stand as alt B); 1.0 mm crown-to-deck · saved showcase/radial/final/showcase-first-reply.md
- 2026-12-14 · showcase (user's session, 0.6.3 plugin cache, outputs in Showcase Test\) · done: 47 components, 104 mates, all EXPECT pass; 1 delta rebuild (link-rod shank hit piston skirt at 90/270°); GIF 248 frames 720² 5.8 MB, low sharpness (screen-res capture); renderer needed a gen_py cache clear and one SolidWorks restart · user: success
- 2026-12-14 · gif-package · sonnet/high · plan-7 rev 3: make_gif dynamic COM + TIFF print capture 3400×2200 (~2.1× screen) + turn angle % 360; rule: sweep/clearance checks on written specs; 0.6.4; re-render 248 frames 720² 4.86 MB, clearly sharper (3× crop checked), low-res kept; stats: 63.5 M tokens (96% cache read), 239.4 min wall / 79.6 active, 0 interventions after Send; METHOD.md, README brief; pytest 40, lint 0/0 on 14 build specs, validate ok · merged 467b32e, Showcase Test\ deleted
- 2026-12-15 · control run (user's session, no skill, plugin disabled, empty folder) · clean: no skill, repo or plugin-cache access; ponytail hooks timed out · 9 parts, 42 instances, 0 mates, ~46 min, 27.6 M tokens (0.35 M uncached); GIF by own numpy rasterizer with cutaway · .overcoder/control-comparison.md
- 2026-12-15 · cost investigation (overseer) · docs/investigation-cost.md: cost ≈ messages × context; waste ranked (orchestration 14 M, static mates ~8 M, tool schemas ~9 M, render, self-inflicted delta); plan-9 drafted, plan-8 superseded
- 2026-12-15 · correction · control totals to GIF delivery: 139 msgs, 29.1 M tokens (0.60 M uncached), $11.60; skill run $20.63 (API list equivalent, prices from the claude-api skill)
- 2026-12-15 · optimal-skill study (overseer) · docs/study-optimal-skill.md: W1–W14 with ponytail verdicts, stock strengths to absorb, project assets, price table (measured + est.), verification ladder; option B dropped; plan-9 on hold; showcase/radial/plan6-run2.md deleted (user)
- 2026-12-15 · handover · seat #4 seated from #3; plan-5–8 and HANDOFF.md removed (git keeps them)
- 2026-12-15 · lean-skill · sonnet/medium · 0.7.0: select: tool lists (28 part, 15 assembly), one-line PASS, tiny parts share a builder, PLACED static parts (no mates), scripts-only numerics, geometry.py profile (link-rod v2 exact, v1 0.27 mm³ off its hand EXPECT), realistic colours, cutaway/orbit/preview rules, mid-plane lint errors (4 legacy engine specs now fail, intended) · merged
- 2026-12-15 · render-robust · sonnet/medium · make_gif resumes from saved frames, 124 of 248 frames rendered (dedupe), explode cost was re-setting all 71 distances per frame (27–31 s → only changed steps), radial v2 re-render ~15 min vs 45, identical by eye; cutaway, orbit, --preview, --out; fixed parts explode: yes · merged, pushed with 0.7.0
- 2026-12-15 · open items (overseer) · SolidWorks measures link-rod v1 at 3965.831 = geometry.py profile; spec EXPECT 3966.1 was hand math (root cause confirmed); test pinned to 0.1; duplicate pattern rule dropped from build-spec; legacy engine specs left failing lint on purpose (verbatim v0.5 record) · local
- 2026-12-18 · run 3 lean-test (user, 0.7.0, Opus) · 64.8 M tokens, $29.88, ~86 min active, render ~13 min; 48 comp, 44 mates, no interference; builders inherited Opus (no model named), re-approval after send, 3 touching-face retries · control-comparison.md § Run 3
- 2026-12-18 · audit (overseer) · run 3 token split measured (main shadow 3D model + re-approval, orchestration at 300 K, 9 M in touching-face retries, 170 overhead builder calls, assembly 2 calls/msg); GIF jumps traced to cutaway/orbit; plan-11 written
2026-12-18 · cut-split · sonnet/medium + 1 fix round · 0.8.0: generic SKILL.md + solidworks.md, cutaway/orbit/preview gone, EXPECT volume optional (lint too), feature counts informational, PLACED 6 decimals, touch rule, plugin ships only the skill, README 3 forms; pytest 41 + 1 skip, lint 0, validate ok · merged 9a2fb7b
2026-12-18 · ab-measure · sonnet/medium + 2 notes · gate PASS: P 16.0 M (parts ratio 0.361 from PASS parts, assembly 2.51 M); front-case FAIL (pattern about Y); run cost 8.87 M; GIF 14.6 min · merged
2026-12-18 · sw-fixes · haiku/low · solidworks.md: circular pattern centre, list_edges, close assembly before render; pytest 41 + 1 skip · merged, pushed
2026-12-20 · checkpoint 1 (user) · first reply 0.43 M, 4 msgs; regression: render via pyvista, not make_gif.py (split moved it to solidworks.md, read only at build) · not sent
2026-12-20 · render-fix · haiku/low · 0.8.1: solidworks.md read before the first reply; Render bullet names make_gif.py, no other renderer; pytest 41 + 1 skip, validate ok · merged, pushed
2026-12-20 · checkpoint 2 (user) · 0.37 M, skill listed but not invoked (SolidWorks closed, prompt names no CAD tool) → pure-Python plan · not sent
2026-12-20 · trigger-fix · haiku/low · 0.8.2 description: model/design/build a part, mechanism or assembly with a CAD tool connected or named, even if not running; pytest 41 + 1 skip, validate ok · merged, pushed
2026-12-20 · checkpoint 3 (user, 0.8.2) · skill triggered; first reply 0.93 M, 7 msgs, 8 calls, 8 min; gate re-projection ≈ 17 M → send recommended
2026-12-20 · checkpoint 3 full run (0.8.2) · user · GIF delivered, 30.16 M vs stock 29.1, gate 23 missed; assembly 8.27 M (3 calls/msg vs run 2's 16), drive-flat fix 3.09 M · —
2026-12-21 · sw-patch-083 · haiku/low · 0.8.3: circular-pattern rule corrected (face bbox centre, not axis), face-only mates, DRIVER flat + 90° creation, rebuild before checks, fix FAILs without asking when nothing shown changes; pytest 41 + 1 skip, validate ok · 0de6b77, not pushed
2026-12-21 · handover · seat #6 seated from #5; LOG order fixed, tips cut to 10
2026-12-21 · cad-script · sonnet/medium · plan 12 run 1: build.py (Python part files, dry pass, one report, parts.png), make_gif --stills, main goal in SKILL.md; fresh subagent 11/11 PASS, 1.76 M tokens (gate 2.5, was 8.9), build 7.8 min; review by overseer · 1b36a33
2026-12-21 · assembly-script · opus/high · plan 12 run 2: build.py also builds the assembly (real mates via AddMate5, poses, DRIVER, interference, origins, stills), hand-changed files kept, 0.9.0; radial 46/41 PASS 125 s, single-cylinder PASS, shifted pin FAILs before mating; holding CommandInProgress: 5 parts 158 s → 56 s; pytest 59 + 2 skip; diff read by overseer · c2e4ae4
2026-12-21 · proof run · user (Opus) · 0.9.0 radial prompt: 4.72 M tokens, 25 msgs, 80 min wall (26 user), build 17 min first-try PASS, render 20 min, no fix round · awaiting user verdict on the GIF
2026-12-22 · lean stock control · user (Opus, no skill, hjbaard MCP, prompt names SolidWorks) · 34.8 M tokens, 151 msgs, 47 min, 173 MCP calls, 0 mates; skill proof run 7.4x fewer tokens, 44 mates; stock GIF clearer (front view, contrasting colours) · first two stock tries went to PyVista and 3D Builds when SolidWorks was not named
2026-12-22 · stock 3D Builds run · user (Opus, no skill, prompt without SolidWorks) · Claude artifact 3D Builds instead of SolidWorks: 23.7 M tokens, 131 msgs (4 agents), real joints in the artifact; GIF 720 px front section view through the cylinders, clearest mechanism of all runs; explode barely separates parts
## Tips
- An exchange costs its whole context (59–250 K tokens), its content almost nothing: put more in each message, never split
- Claude Desktop runs Agent subagents in the background whatever the brief says; rules can't demand foreground there
- "Stop instead of improvising" turns known MCP quirks into FAILs: put each known workaround in solidworks.md
- Estimates of skill savings missed by 2.5× (study: 25 M, run 3: 64.8 M): gate full runs on measured A/B unit costs
- Before dispatching a CAD run: tasklist for SLDWORKS.exe; the user closes SolidWorks between sessions
- MCP part builds: budget ~20 turns per part, not 40 per run
- Skill-only subagents inherit the user's global CLAUDE.md: not a clean room; note it in test docs
- hjbaard MCP timed out (30 s default) at worker start twice; handshake is ~6 s but spikes under load. Fixed: installed exe + MCP_TIMEOUT=120000. If it recurs, user /mcp Reconnects in that session
- SW explode API: select component with SelectByID2 mark=1 before AddExplodeStep2; delete CreateExplodedView's auto chain step; SaveBMP 0,0 keeps framing but parts sit off-centre (zoom-to-fit needed for GIF)
- SolidWorks volumes are the reliable EXPECT check; scripts/geometry.py reproduces them to 0.1 mm³
