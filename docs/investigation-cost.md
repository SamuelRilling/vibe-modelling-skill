# Investigation: is the skill worth its cost?

Date: 2026-12-15. Inputs are two runs of the same prompt on the same machine (Opus 5.5, SolidWorks 2020, solidworks-hjbaard 0.22.0):
- the skill run (0.6.3, [showcase/radial/stats.md](../showcase/radial/stats.md));
- the control run without the skill ([.overcoder/control-comparison.md](../.overcoder/control-comparison.md)).

Every number below was measured from the transcripts unless it is marked *estimate*.

## Verdict

**Partly bloat, and fixable.** The skill run cost 63.5 M tokens and about 122 min. The control cost 29.1 M ($11.60 against $20.63, API list equivalent) and 46.5 min.
- **What the skill bought:**
  - a working SolidWorks mechanism (104 mates, the crank turns);
  - no collisions at 4 crank angles;
  - per-part numeric checks;
  - separate pins;
  - a design you approve before CAD;
  - reusable specs.
- **What the control got without it:** the better look (more realistic detail, cutaway, orbiting camera). Opus alone models well.
- **The cost gap is not "the price of quality".** About half of it is identifiable waste (below). Both corrections in the skill run fixed errors the skill's own process had made:
  - the link-rod volume came from the main session's wrong tangent points;
  - the clash came from a clearance check run on a different shape than the spec.

## How the cost adds up

Every request re-reads the whole context, so **cost ≈ Σ (messages × context per message)**. Cache reads are 96–99% of all tokens in both runs.

| run / part | messages | avg context | tokens |
|---|---|---|---|
| control, single Opus | 139 | ~209 k | 29.1 M |
| skill: main session | 114 | ~241 k | 28.0 M |
| skill: 12 part builders | 177 | ~102 k | 19.1 M |
| skill: assembly builder | 52 | ~232 k (up to 314 k) | 12.4 M |
| skill: link-rod delta (2 builders) | 29 | ~125 k | 3.9 M |

Main session by phase (cache read / output):

| phase | messages | cache read | output |
|---|---|---|---|
| first reply | 8 | 0.9 M | 65.7 k |
| specs | 18 | 3.5 M | 42.4 k |
| parts (orchestrating) | 56 | 14.1 M | 30.1 k |
| assembly | 3 | 0.9 M | 6.6 k |
| delta | 9 | 2.8 M | 10.8 k |
| render | 20 | 5.3 M | 8.2 k |

## Where the waste is, ranked by tokens

1. **Orchestration at a large context: 14 M.** During the parts phase the main session sat at 230–260 k context. It spent 56 messages reading 12 hand-backs and re-checking passing parts (grid volumes).
   - *Fix:* act only on a FAIL, and treat a PASS report as final. *Estimate:* to ~3 M.
2. **Static parts mated one by one: about 8 M.** 60 of the 103 mate lines hold parts that never move (cylinders, heads, plugs, pushrod tubes: 15 + 15 + 10 + 20). The moving chain needs about 23 mates, plus 18 for the separate pins.
   - The assembly builder made 236 CAD calls, and its context grew to 314 k.
   - *Fix:* mate only what moves. Place static parts fixed at computed transforms, or as one rigid sub-assembly per repeated group.
   - *Estimate:* assembly 12.4 M to about 4 M, and 18.6 min to about 8.
   - *Unverified:* that the GIF explode can still move fixed components.
3. **Unused tool schemas: about 9 M.** Every builder loaded `ToolSearch "solidworks-hjbaard", max_results 100`, which took its context from 58 k to about 105 k: about 47 k of schemas, re-read on each of 258 messages.
   - One builder used `select:` and was fine.
   - *Fix:* load a fixed `select:` list of the about 15 tools a part or an assembly needs. *Estimate:* −35 k per builder message.
4. **The render: 125 min, and 5.3 M in the main session.** Every frame is a full SolidWorks rebuild (161 frames, 17–27 s each).
   - 36 of the turn frames repeat poses already rendered.
   - Two SolidWorks crashes lost about 58 min.
   - The main session spent 20 messages at about 260 k context on retries and on patching frames.
   - The control rendered from STL meshes with its own numpy rasterizer in 16 min, with a cutaway and an orbiting camera.
   - *Fix:* render each pose once and cut the biggest measured per-frame cost. Or pose in SolidWorks only to read the component transforms (36 rebuilds, no image capture) and rasterize the exported meshes in Python. The second way stays true to the mates and also allows cutaways and camera moves.
5. **The self-inflicted delta: 6.7 M (main + builders) and 8.5 min.** 0.6.4 already requires the checks on the written shapes.
6. **Output tokens in the main session: 108 k for the first reply and specs.** That is more than the control's entire output (92 k). Output is the most expensive token class.
   - It comes from numeric sweeps and volume work in the session.
   - *Fix:* do it in scripts that print results only, and keep CAD-checkable items (clearance across the cycle) for `check_interference` at N angles on the built assembly. *Estimate:* modest, but the cost is high per token.
7. **The environment's base context: about 86 k before any work (both runs), and 58 k for each subagent.** This is the user's agent, skill and rules listings plus the MCP instructions, and it is not the skill's. Fewer plugins in CAD sessions would cut every message in both runs. *Unmeasured:* the size of a bare setup.

Cheap and not worth chasing: SKILL.md itself (about 6.5 k tokens, about 0.7 M over the whole run).

## The architectures considered

| option | what changes | expected cost | keeps |
|---|---|---|---|
| **A. lean orchestrated** (recommended) | fixes 1–5: act on FAIL only, mate only moving parts, `select:` tools, faster render, checks on the written shapes | *estimate* 20–30 M, about 60 min | everything the skill buys |
| B. single agent with the skill: **dropped** | the main session builds the parts and mates itself, as in the control | *estimate* about 45 M and about $15, more than the control | everything; less hand-off time |
| C. Sonnet main session | the same as A with a cheaper model | fewer dollars per token; quality unknown | to be tested |
| D. no skill plus a short prompt suffix | "mate the moving parts, check interference over a turn, compute expectations first" | close to the control plus the mates: *estimate* about 40 M | the mechanism; no approval, no specs |
| E. skill as first reply only | design and approval, then free build | close to D plus the reply | the approval |

The control was cheap because it made few calls: no specs, no mates, interference checked at one angle only. Being one agent was not what made it cheap. A single agent that does the skill's work pays its large context on every call, so B is likely the most expensive, not the cheapest. It is dropped: no run that probably costs more than the control. The full option study, with prices, is [study-optimal-skill.md](study-optimal-skill.md).

## Quality lessons from the control

- **Realistic default colours** (alloy, dark barrels, brass tubes) read better than a translucent blue case. Keep translucency for when the inside must show.
- **A two-sketch loft** (nose case) worked first try. The Ceiling's loft ban is stricter than the builder needs.
- **Opus worked around 4 refused MCP calls quickly.** Several design-intent rules exist only to suit the builder's limits, and a strong builder may not need them. Trim only after the lean run shows that dropping them does not cause failures.
- **A cutaway shows the mechanism**, which the explode does not. It is cheap with a Python rasterizer and hard in SolidWorks.

## What stays

- Separate pins at display detail.
- The approval reply.
- Volume and bbox EXPECT for each part.
- Interference over the cycle.
- GIF frames posed by the CAD's own mates.

None of these is where the cost goes.
