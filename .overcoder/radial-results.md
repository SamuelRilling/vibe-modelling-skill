# Radial engine showcase: results

## Post summary (best results)

One prompt, then "Send", gave a 5-cylinder radial engine in SolidWorks 2020 and a GIF of it running and exploding.

- **Model:** 12 part designs, 47 components, 104 mates.
- **Self-checked:** every part and the assembly passed their own checks: volume, bounding box, motion, and interference at 4 crank angles. The one clash the agent found, between a link rod and a piston, it fixed itself.
- **Hands-off:** 0 messages typed after "Send".
- **Time:** about 2 h from prompt to GIF. That is 11 min for the design reply, 66 min to build every part and the assembly, and 45 min to render the GIF.
- **Agents:** 1 Opus orchestrator and 15 Sonnet builder subagents, 645 tool calls, 513 of them to SolidWorks.
- **Tokens:** 63.5 M, of which 96% were cache reads (2.3 M uncached).

## Time breakdown (not for the post)

Sources: `showcase/radial/stats.md` for the showcase session and the gif-package session report for the re-render.

| phase | wall | active | waiting | in the post |
|---|---|---|---|---|
| first reply | 46.3 | 11.4 | 34.9 you reading, before "Send" | 11 (design) |
| specs | 8.2 | 8.2 | 0 | 66 (build) |
| parts, 12 subagents in sequence | 30.4 | 30.4 | 0 | |
| assembly, 1 subagent | 18.6 | 18.6 | 0 | |
| link-rod delta, 2 subagents | 8.5 | 8.5 | 0 | |
| render, 3 tries (showcase session) | 127.4 | 2.5 | 124.9 on the render job | 45 (render) |
| **total** | **239.4** | **79.6** | **159.8** | **122** |

### Render

| try | minutes | result |
|---|---|---|
| 1 | 0.1 | crashed at once: stale pywin32 type cache (gen_py) |
| 2 | 53.1 | SolidWorks dropped its COM connection ("RPC server unavailable"), so no GIF |
| 3 | 71.8 | GIF written after a SolidWorks restart; the second crank turn was frozen and patched by copying frames |
| re-render, 0.6.4 (package run) | 5 + 45 | the first try died when SolidWorks crashed; after a restart, the sharp GIF in 45 min |

The post uses 45 min: the render that produced the published GIF, with the current renderer. Counting the showcase session's own successful render (71.8) instead, the total would be about 149 min.

### Why the agent was waiting

The render is one script, `make_gif.py`, driving SolidWorks over COM. The agent started it as a background job, and nothing else was left to do, so it idled until the job reported. 124.9 of the 127.4 render minutes are that wait.

The job is slow for three reasons:

1. **Every frame re-solves the whole assembly.** There are 161 distinct frames: 72 turn, 88 explode (11 steps × 8) and 1 collapsed. The 88 collapse frames are reversed copies. Each frame calls `ForceRebuild3` on 47 components and 104 mates, and each explode frame also toggles the exploded view off and on. That came to about 27 s per frame in try 3 and about 17 s per frame in the 0.6.4 re-render on a fresh SolidWorks (derived: minutes ÷ 161).
2. **A third of the turn is wasted.** The turn covers 720°, but an angle mate stops at 360°, so frames 36–71 repeat the same poses: 36 rebuilds for nothing, about 10–16 min.
3. **Crashes in long sessions.** SolidWorks dropped the connection after 53 min in try 2, and crashed 5 min into the re-render after the earlier long render. That lost about 58 min in all. The MCP guide notes that SolidWorks memory grows in long sessions.

Plan 8 run 2 targets 1 and 2: time the steps, render each pose once, and cut the biggest measured cost. The target is ≤ 25 min.
