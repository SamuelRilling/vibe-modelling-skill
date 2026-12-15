# Study: the optimal skill

Date: 2026-12-15. This is an investigation only: it schedules no build runs. It proposes every upgrade that could make the skill cheaper and faster than a stock run while giving a better result. Each weak point gets a ponytail verdict (delete, shrink or keep).

**Sources:**
- the skill run: 0.6.3, session b9a30289 plus 15 subagents, [showcase/radial/stats.md](../showcase/radial/stats.md);
- the stock Opus run: session 3202bc5a, [.overcoder/control-comparison.md](../.overcoder/control-comparison.md);
- [investigation-cost.md](investigation-cost.md).

Figures are **measured** from transcript usage unless marked *est.*

**Prices** (the `claude-api` skill, cached 2026-11-03), per million tokens:
- **Opus 5.5:** $4 input, $20 output, $0.20 cache read.
- **Sonnet 5.5:** $2 input, $10 output, $0.10 cache read.
- **Haiku 5.5:** $0.10 input, $0.50 output, for prompts up to 100 K tokens; above that, $0.50 and $2.50.
- **Cache writes:** 1.25× input for the 5-minute cache, 2× for the 1-hour cache.
- **What the runs actually used:** main sessions wrote 1-hour caches; subagents wrote 5-minute ones.
- **What the dollar figures mean:** API list-price equivalents. A Pro plan is not billed per token, but the same work uses its limits in about the same proportion.

## 1. The bar

| | Skill run 0.6.3 | Stock Opus run |
|---|---|---|
| Prompt to GIF delivered | 122 min with the published 45-min render (149 with the session's own 72-min render), user read time excluded | **46.5 min** (CAD done at 25.6) |
| Tokens, all four counters | 63.5 M | **29.1 M** |
| Uncached (input + output + cache write) | 2.26 M | **0.60 M** |
| **Price** | **$20.63** (main Opus $11.78, builders Sonnet $8.85) | **$11.60** |
| Result | working mechanism (104 mates), no collisions at 4 angles, EXPECT per part, separate pins, approved design, reusable specs | better look and a cutaway GIF; 0 mates (static pose; the motion exists only in its own Python), 10 pushrod tubes sunk 59 mm³ into the case, no numeric targets |

**Target for the optimal skill:**
- ≤ $11.60 and ≤ 29 M tokens;
- ≤ 46.5 min from prompt to GIF, not counting the user's read time;
- the skill run's engineering, plus the stock run's look.

Sections 6–7 show that cost and tokens are reachable, and that time is a close call.

## 2. Where each run spends (measured)

| phase | stock: msgs | stock: $ | skill: msgs (main + builders) | skill: $ |
|---|---|---|---|---|
| design (stock: kinematics and setup; skill: first reply) | 10 | 1.78 | 8 | 2.50 |
| specs | — | — | 18 | 1.99 |
| parts | 94 (182 SolidWorks calls, 9 parts) | 5.03 | 56 + 177 (205 SolidWorks calls, 12 parts) | 3.92 + 5.14 = **9.06** |
| assembly | 17 (55 calls, 0 mates) | 1.31 | 3 + 52 (236 calls, 104 mates) | 0.39 + 2.59 = **2.98** |
| clash fix | — | — | 9 + 29 | 1.00 + 1.12 = **2.12** |
| renderer: write, run, deliver | 18 | 3.48 | 20 | 1.98 |
| **total** | 139 | **11.60** | 372 | **20.63** |

By token class:

| | cache read | cache write | output |
|---|---|---|---|
| skill | 43% ($8.86) | 34% ($6.93) | 23% ($4.83) |
| stock | 49% | 35% ($4.01) | 16% |

Two figures matter most:
- **Cache writes are a third of the bill.** Every builder subagent pays a fresh write of about 105 K tokens: base context plus tool schemas, 15 × about $0.26.
- **Output costs $20 per million on Opus.** The skill's main session wrote 108 K output tokens before any CAD.

## 3. Weak points, with the ponytail verdict

Each row is a proposal: the measured evidence, the laziest fix that holds, the saving and how sure we are. Savings are *est.* against the skill run.

| # | Weak point | Evidence | Ponytail | Upgrade | Saves | Conf. | Verify |
|---|---|---|---|---|---|---|---|
| W1 | Main session re-checks passing parts | 56 main messages at 230–260 K context during the parts phase, $3.92 | **delete** | A PASS report is final. The main session acts only on FAIL. Builders report one line on PASS and details only on FAIL | ~$3.1, ~5 min | high | none |
| W2 | Builders load 100 tool schemas | ToolSearch `max_results 100`: context 58 K → 105 K per builder; 258 messages re-read it; 15 cache writes | **shrink** | A fixed `select:` list of the about 15 tools a part or assembly uses, written in SKILL. One builder already did this | ~$2.2–3.0 | high | none |
| W3 | Static parts mated one by one | 60 of 103 mate lines hold parts that never move (cylinders, heads, plugs, tubes); 236 assembly calls; builder context up to 314 K | **delete those mates** | Mate only the driven chain and its pins (about 41 mates). A repeated static group becomes one sub-assembly, built once and inserted N times fixed at computed transforms. The stock run did exactly this (`cylinder_set` × 5) | ~$1.8, ~10 min | medium | that the GIF explode still moves parts inside the fixed sub-assemblies |
| W4 | The render rebuilds SolidWorks for every frame | 161 frames at 17–27 s; 36 repeat poses; 2 crashes (−58 min); the main session spent $1.98 on retries and patching | **shrink** | Ship a renderer: SolidWorks only poses (36 rebuilds per turn, reading component transforms, no capture); the explode is computed from its vectors; frames are rasterized in Python from STLs exported once; previews before the full render; frames written as they come (resumable). Lazier fallback: keep SolidWorks capture and only dedupe poses | 45 → ~10 min (*est.*), ~$1.5 | medium | the speed of posing and rasterizing; the look against SolidWorks shading |
| W5 | A self-inflicted clash, then a rebuild | the clearance check ran on a different shape than the spec; $2.12 and 8.5 min | **keep the rule, and ship the tool** | 0.6.4 already says to check the written shapes. Ship `scripts/linkage.py` (slider-crank and master/link rods: piston positions, rod angles, minimum clearance over a turn). The skill run and the stock run each worked this math out ad hoc | ~$2.1, 8.5 min | medium | none (pure math; testable) |
| W6 | A heavy first reply | 65.7 K Opus output tokens ($1.31) plus its cache writes; $2.50 in all | **shrink** | Numeric checks run in shipped scripts (linkage, geometry) that print results only; the reply carries the numbers, not the working | ~$0.8 | medium-low | output size on the next run |
| W7 | Specs: 13 files, prose and volumes | $1.99, 8 min; one volume was wrong (the main session's own tangent points) | **shrink** | No prose lines. EXPECT is bbox with coordinates, feature count, and volume only where `geometry.py` computes it (otherwise the CAD's volume is reported, not gated). Keep the specs: they are the handoff that lets a cheaper model build | ~$0.6, ~3 min | medium | that EXPECT without volume still catches errors |
| W8 | An Opus main session for orchestration | after "Send" the main session mostly dispatches and reads reports | **swap the model, after a test** | Option C: a Sonnet main session. A Sonnet session *can* still start Opus subagents (the Agent tool takes `model`; a costlier model is allowed when a skill asks), but none is needed: builders are Sonnet or Haiku | main $ × 0.5 | unknown | a **stock Sonnet run** as its baseline, then the lean skill on Sonnet |
| W9 | Sonnet builders for mechanical work | building from an exact spec is execution, not design | **swap, after a test** | Haiku 5.5 builders: 20× cheaper than Sonnet per token while the prompt stays ≤ 100 K, which W2 makes possible (base about 60 K) | builders ~$4.5 → ~$0.5 | low | a few small parts built by Haiku from existing specs |
| W10 | The environment's base context | builders start at 58 K, of which about 33 K is your skill list (~9 K), agent list (~6 K), MCP instructions (~6 K), deferred tools (~6 K) and rules (~6 K); main sessions start at about 86 K | **not the skill's** | Document a minimal CAD setup (fewer plugins and rules) in the README. A plugin-shipped builder agent with a tool allowlist might drop some of these lists | ~10 M tokens for the skill run, ~4 M for the stock run | low | count the first-message tokens of a restricted agent |
| W11 | Tiny parts each get their own builder | knuckle pin, wrist pin, pushrod tube and plug builders each paid about 105 K of base writes for 6–9 CAD calls | **shrink** | One builder per group of tiny parts (≤ ~8 features in all) | ~$0.8, ~2 min | medium | none |
| W12 | The look is worse than stock | translucent blue case, chunky heads, one plug per cylinder | **add, at no cost** | Realistic material colours by default (translucency only when the inside must show). The Ceiling allows a two-sketch loft (the stock run's nose case built first try). Display detail starts with what a reference photo of the object shows (for an engine: plugs per cylinder, rocker boxes, nose case, prop hub). The render gets an optional section cut | $0 | medium | judge by eye on the next run |
| W13 | SKILL.md is 318 lines (~6.5 K tokens) | ~0.7 M cache reads per run (~$0.15) | **leave it** | Not a cost lever. Trim only rules that a lean run shows a strong builder doesn't need | — | — | — |
| W14 | Long idle waits | a 1-hour cache that expires during a long render rewrites the whole main context at 2× input | **delete the cause** | W4's ≤ 10-min render keeps the main session warm | small | high | none |

Cut by ponytail and not proposed:
- **Batching big parts per builder.** It saves hand-backs but grows the builders' context: about a wash. W11 batches only the tiny parts.
- **A spec-set checker, `geometry.py solid`, a builder contract** (investigation-v05). No run has shown a need.
- **Parallel builders.** There is one SolidWorks instance.
- **A "foreman" subagent that runs the builders.** Subagents cannot start subagents.
- **Single-agent build with the skill (option B).** *Est.* about 45 M tokens and about $15: more than the stock run. **Dropped** (your rule: no run that probably uses more tokens).

## 4. Strengths of the stock run, and how to absorb them

| Strength | Why it worked | Absorb as |
|---|---|---|
| Few calls: no specs, no mates, one interference check | cost is messages × context | W1, W3, W7, W11: cut calls, not checks |
| No approval wait | builds at once | keep approval (it is the skill's value), and honour a "build without asking" in the prompt by skipping straight to specs |
| Kinematics first: it tuned the link-rod length so every TDC was within 0.5 mm | real engineering in about 40 lines | W5: ship `linkage.py` |
| A repeated sub-assembly (`cylinder_set` × 5) | one build, five inserts | W3 |
| A realistic look (two plugs, rocker boxes, lofted nose, prop hub with bolts, I-beam rod, material colours) | Opus's own picture of a radial engine | W12 |
| A cutaway, an orbiting camera, preview frames before the full render | its renderer drew the meshes itself | W4: the shipped renderer does all three |
| Batched independent calls | ~2.1 calls per message | already equal in both runs (2.1); nothing to gain |

What the stock run lacked, and the skill should keep:
- **A mechanism in CAD.** The stock run wrote "SolidWorks can't animate through these tools", which is wrong: the angle-mate DRIVER works.
- **Collision-free over the cycle.**
- **Numeric targets.**
- **Approval.**
- **Reusable specs.**
- **Not having to write a renderer.** The stock run spent $3.48 and about 20 min writing, debugging and running one.

## 5. What the project already has (the advantage if everything else goes)

- **`make_gif.py`.** The stock run had to write its renderer. The skill ships one, so a fast, reliable one (W4) is pure saving: about $3 and about 15 min against stock.
- **The spec format with EXPECT.** This is what lets a cheaper model build (W8, W9). The stock run's quality depends on Opus building everything; the skill's need not.
- **The DRIVER / angle-mate method and the explode from the spec.** The stock run believed motion in CAD was impossible.
- **`lint_spec.py` and `geometry.py`.** Format and volume checks for free, with no thinking tokens.
- **Design-intent knowledge of the MCP's limits.** The stock run hit 4 refused calls (mirror ×2, pattern axis, missing face) and worked around them. The skill's rules avoid most of these.
- **`stats.py`.** Every claim above is measurable on the next run.

## 6. Price comparison: measured and estimated

API list-price equivalent, the same radial prompt.

| run | tokens | price | prompt to GIF | basis |
|---|---|---|---|---|
| skill 0.6.3 | 63.5 M | **$20.63** | 122 min | measured |
| stock Opus | 29.1 M | **$11.60** | 46.5 min | measured |
| stock Sonnet | 29–40 M | $6–8 | ? | *est.*: the same calls at half the price; Sonnet may need more turns. **Must be run** before option C means anything |
| B: single agent with the skill | ~45 M | ~$15 | ~65 min | *est.*: **dropped** |
| D: stock Opus plus a short prompt suffix (mate the moving parts, check over a turn) | ~35 M | ~$14–15 | ~55 min | *est.* |
| E: skill as first reply only | ~38 M | ~$16–17 | ~60 min | *est.* |
| **A: lean skill** (W1–W7, W11, W12; Opus main, Sonnet builders) | **~25 M** | **~$10** | **~50–60 min** | *est.*: main ~$5.6, builders ~$4.7 |
| A + Sonnet main (C) | ~25 M | ~$7.5 | same | *est.*; needs the stock-Sonnet baseline |
| A + Haiku builders (W9) | ~25 M | ~$6 (Opus main) / ~$3.5 (Sonnet main) | same | *est.*; quality unknown |

How A's estimate is built:

| | Main session (Opus) | Builders (Sonnet) |
|---|---|---|
| Cache read | design 1 M, specs 2.5 M, orchestration 2.8 M, assembly 0.9 M, render 1 M; ≈ $1.6 | 17 M; ≈ $1.7 |
| Output | ≈ 100 K; ≈ $2.0 | ≈ 110 K; ≈ $1.1 |
| Cache write | ≈ 250 K at 1 hour; ≈ $2.0 | ≈ 0.75 M at 5 min; ≈ $1.9 |

## 7. The optimal skill, assembled

1. **First reply:** as now (proposal, approval), but the numbers come from `linkage.py` and `geometry.py` and the reply shows results only. Detail starts from a reference look.
2. **Specs:** terse, with EXPECT = bbox + feature count + volume where computable. Linted.
3. **Parts:**
   - one builder per part, or per group of tiny parts;
   - a fixed `select:` tool list, Sonnet (Haiku once proven);
   - a one-line PASS; the main session acts only on FAIL.
4. **Assembly:** static repeated groups as fixed sub-assemblies; mates only on the driven chain and its pins; interference at 8 crank angles in CAD.
5. **Render:**
   - SolidWorks poses, Python draws;
   - a preview first, resumable;
   - realistic colours, an optional section cut and camera path;
   - a target of ≤ 10 min.

*Est.* about $10 (Opus main) or about $7.5 (Sonnet main); about 25 M tokens; about 50–60 min; a mechanism in CAD, no collisions over the cycle, and the stock look.

**Time is the hard part:** about 15–19 min of design and specs are the price of approval and of a reusable spec. Parity with 46.5 min needs a render of 10 min or less, parts in 20 min or less, and design plus specs of 12 min or less.

## 8. Checks before any of this is promised

Cheapest first:
1. **Count, not build** (no CAD):
   - the first-message tokens of a builder with a `select:` list, and of a plugin agent with an allowlist (W2, W10);
   - `linkage.py` against the radial numbers (piston 1 at 68.00 / 54.70 / 44.00 / 54.70).
2. **Small CAD:**
   - fixed sub-assembly explode (W3): two parts;
   - three Haiku part builds from existing specs (W9);
   - renderer timing on radial v2 (W4).
3. **Full runs, each only if the steps before it pass:**
   - **stock Sonnet;**
   - **lean A;**
   - **lean A on Sonnet.**
