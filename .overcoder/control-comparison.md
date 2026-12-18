# Radial engine: skill run vs control run (no skill)

Same prompt. Same machine, model (Opus 5.5), SolidWorks 2020 and solidworks-hjbaard 0.22.0.
- **Skill run:** session b9a30289, plugin 0.6.3.
- **Control run:** session 3202bc5a, plugin disabled, folder `no-skill-radial-test\`.

## Was the control clean?

Yes. No skill content and no repo content reached it.
- **Skill listing:** `vibe-modelling-skill` is not in it, and there are 0 Skill calls.
- **Paths:** 0 tool calls touch a path with `vibe-modelling`, `plugins`, `showcase`, `.claude` or `make_gif`. Its project memory is empty (new folder).
- **Ponytail:** both of its hooks ("Loading ponytail mode", "Tracking ponytail mode") timed out at 5 s and were cancelled. Ponytail mode never loaded, and the ponytail skill was listed but never called.
- **What it did get, and so did the skill run:**
  - `~/.claude/CLAUDE.md`, which asks for concision and simplicity;
  - the ECC python rule files, loaded when it touched `.py` files;
  - the solidworks-hjbaard server instructions (the MCP's own guide);
  - numpy, matplotlib and PIL, already installed.
- **Not used:** no web search, and the MCP guide resource was never read.

## Workflow

| | Skill run | Control run |
|---|---|---|
| Before building | design reply (12 parts, checks, explode plan), then waits for "Send" | none: builds right away, nothing to approve |
| Orchestration | Opus writes 13 specs with EXPECT (volume, bbox, features), then 15 Sonnet subagents build one part each, then the assembly | one Opus session builds every part itself, with direct MCP calls |
| Mechanism | 104 mates, with an angle mate as the DRIVER: the assembly turns in SolidWorks | **0 mates**: 42 instances placed by fixed transforms at crank 0°. The motion exists only in its own Python kinematics |
| Checks | EXPECT per part; interference at 0/90/180/270°; motion | 4 screenshots, 1 bbox, interference 3× at crank 0° only |
| GIF | SolidWorks renders each frame (`make_gif.py`): rebuild, explode view, capture | STL export, then its own numpy z-buffer rasterizer moves the meshes with its own kinematics |

## Results

| | Skill run | Control run |
|---|---|---|
| Part designs | 12 | 9 |
| Instances | 47 | 42 (in 5 cylinder sub-assemblies) |
| Features (modelling calls) | 71 (sum of EXPECT) | about 70 |
| Mates | 104 | 0 |
| Size | about 200 (spec) | 211 × 202 × 117 mm |
| Interference | none at 4 crank angles | at 0° only: 10 pushrod tubes sunk 58.9 mm³ each into the crankcase ("by design"), plus line-to-line pistons and pins (0.01–0.15 mm³) |
| Pins | knuckle and wrist pins are parts, and they explode out | integral to the master rod and the pistons |
| Plugs / pushrod tubes per cylinder | 1 / 2 | 2 / 2 |
| Extra detail | ring grooves, rear cover, coloured, translucent case | rocker boxes, lofted nose case, prop hub with bolt ring, counterweights, I-beam master rod, 9-fin barrel, 10 front bolts |
| Kinematics | SolidWorks mates; piston 1 at 68.00/54.70/44.00/54.70 | own master/link-rod model, link length tuned so every TDC is within 0.5 mm of 70 |
| Spec / reusable source | 13 spec files, 2 deltas | none (3 render scripts) |

## Statistics

| | Skill run | Control run |
|---|---|---|
| Prompt to CAD done | 77 min (design reply 11 active, build 66) | 25.6 min |
| GIF render | 45 min (sharp re-render; 72 in-session) | 16 min, own rasterizer (12:41 to 12:57) |
| Prompt to GIF, no waiting | about 122 min | 46.5 min (to the GIF's delivery) |
| User messages | 2 (prompt, "Send") | 1 |
| Tokens, all four counters | 63.5 M | 29.1 M (to the GIF's delivery; 27.6 M to the render start) |
| Tokens, uncached (input + output + cache write) | 2.26 M | 0.60 M |
| Price, API list equivalent | $20.63 (Opus main $11.78, Sonnet builders $8.85) | $11.60 |
| API messages | 372 | 139 |
| Tool calls | 645 (513 SolidWorks) | 290 (240 SolidWorks) |
| Failed CAD calls | 1 part EXPECT miss, 1 interference failure (both fixed) | 4 refused calls (mirror ×2, axis, face), worked around |
| Agents | 1 Opus + 15 Sonnet | 1 Opus |

## GIF

| | Skill run | Control run |
|---|---|---|
| Frames, size | 248, 720 × 720, 60 ms, 4.9 MB | 197, 640 × 480, 40 ms, 6.0 MB |
| Sequence | 2 crank turns from a fixed isometric view, an 11-step explode, then the reverse | turning outside; then a section cut opens the engine and it runs cut open (master and link rods visible); then it closes; then an explode with the camera orbiting |
| Truth to the CAD | every frame is SolidWorks posed by its own mates | the meshes are moved by the agent's own kinematics; SolidWorks never moves anything |
| Look | SolidWorks shading, flat colours, translucent case | flat-shaded rasterizer with no edge lines; the section has no caps and jagged cut edges; more cinematic camera |

## Verdict

**The control wins on cost and show.** It took about a third of the time (46 vs 122 min). It used 2.2 times fewer tokens (3.8 times fewer uncached) and cost 1.8 times less ($11.60 vs $20.63). It looks more like a real radial: two plugs per cylinder, rocker boxes, a nose case. Its GIF is more cinematic: a cutaway and an orbiting explode.

**The skill run wins on engineering.**
- Its SolidWorks assembly is a working mechanism: 104 mates, and the crank turns in CAD. The control's assembly is a static pose at 0° with 0 mates; the running engine exists only in a Python script.
- The skill run is collision-free at four crank angles. The control left 10 pushrod tubes sunk into the crankcase, and checked only 0°.
- In the skill run every part matched a precomputed volume and bounding box. The control used no numeric targets, only screenshots.
- The skill run's pins are separate parts. It leaves reusable spec files. You approved the design before any CAD.

**Caveats.**
- One run each.
- The control had no approval step to wait on.
- The skill run's render is slower because SolidWorks renders every frame, which is the price of the GIF being the CAD itself.
## Run 3: skill 0.7.0 (2026-12-15 → 12-18, session 02adfd62, folder `radial test 0.7\`)

| | Stock Opus | Skill 0.6.3 | Skill 0.7.0 |
|---|---|---|---|
| Tokens | 29.1 M | 63.5 M | 64.8 M |
| Price (API list) | $11.60 | $20.63 | **$29.88** (main $13.51, 13 builders $16.37, all Opus) |
| API messages | 139 | 372 | 475 (main 89, builders 386) |
| Active time, prompt → GIF | 46.5 min | ~122 min | ~86 min (design 15, re-approval 7, build + render 64) |
| Render | 16 min | 45 (72 in session) | ~13 min incl. preview, no crash |
| User messages | 1 | 2 | 3 (a second "Send now": re-approval after send) |
| Mates | 0 | 104 | 44 (static parts PLACED) |
| Interference | at 0° only, tubes sunk into case | none at 4 angles | none at 4 angles |
| Builder retries | — | 1 part + assembly delta | 3 (rear case 1, head 2) + 1 assembly re-place |
| GIF | cutaway, orbit | turn + explode | turn, cutaway turn, 12-step explode; 216 frames, 10.9 MB |

Why it cost more (measured):
- **Builders ran on Opus.** SKILL never names a builder model; Agent calls passed none, so they inherited Opus. At Sonnet rates the same work is ~$8.2 cheaper (*est.* total ~$21.7).
- **`select:` worked:** builder context after loading tools 74 K (was ~105 K).
- **Re-approval after send:** the explode check ran only after "Send", changed approved values and asked again; the 1.5-day gaps rewrote the main cache (1-hour writes $5.36 of the main $13.51; output $3.51).
- **Three builder retries** ($3.9): faces that only touch (tangent cut, stub on flange, bore end on plug hole) refused by SolidWorks.
- **Assembly** still 99 messages, 13.8 M tokens (max context 246 K), plus a follow-up: PLACED positions rounded, overlapping 0.6 mm³ → rewritten to 6 decimals.
