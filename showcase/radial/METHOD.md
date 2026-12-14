# How the radial-engine showcase was made

One prompt and one word, "Send", turned into a 5-cylinder radial engine in SolidWorks 2020 and a GIF of it running and exploding. The run succeeded: every part and the assembly pass their EXPECT, and nothing was typed after "Send". It was not clean. One part was sent back to its builder, the assembly failed its interference check and needed a second version of the link rod, the renderer took three tries, and the first GIF had to be repaired by hand. Every number below comes from [stats.md](stats.md), which [stats.py](stats.py) computes from the session's transcripts and the files in [build/](build/).

## The prompt

> Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads.

Then "Send" ([PROMPT.md](PROMPT.md) takes the prompt apart). The skill was `vibe-modelling-skill` 0.6.3 from the plugin cache, in an empty folder. The main session ran Claude Opus 5.5 and built each part, and the assembly, in its own Claude Sonnet 5.5 subagent. SolidWorks 2020 SP0 (Spanish) was driven through the `solidworks-hjbaard` MCP server. The user typed the prompt and "Send" and nothing else.

## What happened

Times are UTC from the transcripts; the machine's clock was one hour ahead.

1. **First reply** (15:03–15:15, then 35 min of the user reading). The skill swept the crank and rods numerically, then proposed the whole design in one reply: sizes, 12 parts, the mechanism, edges, an 11-step explode, colours and the render. [The reply](final/showcase-first-reply.md). The user sent "Send" at 15:49.
2. **Specs** (15:49–15:58). The session started SolidWorks, which was not running, computed volumes and bounding boxes with a numeric helper, wrote 12 part specs and the assembly spec, and linted them.
3. **Parts** (15:58–16:28). One subagent per part, one at a time. All 12 passed their EXPECT. The session cross-checked volumes by hand and on a grid. One part went back: the link-rod builder's EXPECT failed on volume, the main session traced it to wrong tangent points in its second rod body, computed the correct profile and sent it back, and the next try passed. Builders reported four limits of the CAD tool without changing a spec: the pattern tool spaces copies evenly over 360° (the master rod's four holes became four features), the spec's two-decimal crankcase corners made SolidWorks drop two pattern copies (the builder used exact corners), the crankcase has 6 separate patterns, and AISI 4140 is not in the material database (Alloy Steel instead).
4. **Assembly** (16:28–16:47). One subagent built 47 components and 104 mates. Its report failed the interference EXPECT at DRIVER 90° and 270° (the link rods of cylinders 3 and 4 against their pistons and bores).
5. **Link-rod delta** (16:47–16:55). The cause was the session's own sweep check: it assumed a link-rod shank half-width of 4 while the written spec drew a shank about 6.5 wide. The session reproduced the clash numerically, sized a slimmer tapered shank, wrote a delta spec, and two subagents built link-rod v2 and re-mated the four rods as assembly v2. All EXPECT items then passed. The v1 files are kept in `build/`.
6. **Render** (16:55–19:02). Three tries with `make_gif.py` 0.6.3: it failed at once on a cached Python–SolidWorks type library; the second try ran 53 min, then SolidWorks dropped its RPC connection; after a restart the third ran 72 min and wrote the GIF. The second of the two crank turns was frozen (the driver's angle mate does not go past 360°), so the session replaced those frames with the first turn's, which are the same poses, and delivered that GIF: [radial5-engine-v2-lowres.gif](build/radial5-engine-v2-lowres.gif).
7. **Sharp re-render** (this package, no rebuild, no spec change). `make_gif.py` 0.6.4 binds SolidWorks by dynamic dispatch, captures each frame as a TIFF print capture and wraps the turn angle at 360°. The first full re-render died 5 min in, in the explode steps, with a COM exception, and SolidWorks (up since the earlier render) had crashed by the time I looked; after a restart the re-render ran 45 min. Result: [radial5-engine-v2.gif](build/radial5-engine-v2.gif), 248 frames, 720 × 720 px, 4.86 MB, from TIFF print captures of 3400 × 2200 px (about 2.1 times the 1920 × 869 screen buffer) averaged down with a Lanczos filter.

## The numbers

Every table is copied from [stats.md](stats.md), which has more (per-subagent tokens, the render runs, the quoted evidence).

**Wall clock, minutes.** Active is time between transcript events at most 5 min apart, plus model generation. Idle is longer waits: for the user's message, or for a job, subagent or tool result.

| phase | from | to | wall | active | idle (user) | idle (job) |
|---|---|---|---|---|---|---|
| first reply | 15:03 | 15:49 | 46.3 | 11.4 | 34.9 | 0.0 |
| specs | 15:49 | 15:58 | 8.2 | 8.2 | 0.0 | 0.0 |
| parts | 15:58 | 16:28 | 30.4 | 30.4 | 0.0 | 0.0 |
| assembly | 16:28 | 16:47 | 18.6 | 18.6 | 0.0 | 0.0 |
| link-rod delta | 16:47 | 16:55 | 8.5 | 8.5 | 0.0 | 0.0 |
| render | 16:55 | 19:02 | 127.4 | 2.5 | 0.0 | 124.9 |
| **total** | 15:03 | 19:02 | **239.4** | **79.6** | **34.9** | **124.9** |

**Tokens**, by role. The four counters are as the API reports them. Cache read is the context re-read on every request, so it dominates; input + output + cache write is what was not a cache hit.

| role | API messages | input | output | cache read | cache write | all four |
|---|---|---|---|---|---|---|
| main session | 114 | 275 | 163,771 | 27,459,752 | 376,480 | 28,000,278 |
| part builds (12 subagents) | 177 | 358 | 72,674 | 18,018,830 | 1,042,924 | 19,134,786 |
| assembly build (1 subagent) | 52 | 104 | 67,380 | 12,088,093 | 283,338 | 12,438,915 |
| link-rod v2 delta (2 subagents) | 29 | 58 | 15,735 | 3,623,222 | 240,728 | 3,879,743 |
| **total** | 372 | **795** | **319,560** | **61,189,897** | **1,943,470** | **63,453,722** |

**Tool calls per phase** (a subagent's closing report is not counted).

| phase | main | subagents | of which SolidWorks MCP |
|---|---|---|---|
| first reply | 8 | 0 | 0 |
| specs | 21 | 0 | 2 |
| parts | 44 | 232 | 205 |
| assembly | 2 | 239 | 236 |
| link-rod delta | 8 | 74 | 69 |
| render | 17 | 0 | 1 |
| **total** | **100** | **545** | **513** |

**What was built.**

| what | count |
|---|---|
| part designs (one spec each) | 12 |
| features, summed over the part specs' EXPECT | 71 |
| instances in the assembly (EXPECT) | 47 |
| mates in the assembly (EXPECT) | 104 |
| mate lines in the assembly spec | 103 |
| files in build/ | 33 |
|   .gif files | 2 |
|   .sldasm files | 2 |
|   .sldprt files | 13 |
|   .txt files | 16 |

The assembly spec lists 103 mates; the assembly subagent's report counts the driver's angle mate as the 104th, which is what EXPECT says. There are 13 part files because the link rod exists as v1 and v2.

**Deviations.** The link-rod delta is step 5 above. The renderer runs, with the first transcript line that shows each failure:

| started | finished | minutes |
|---|---|---|
| 16:55 | 16:55 | 0.1 |
| 16:55 | 17:49 | 53.1 |
| 17:49 | 19:01 | 71.8 |

| event | UTC | evidence |
|---|---|---|
| gen_py cache | 16:55 | `AttributeError: '<win32com.gen_py.SldWorks 2020 Type Library.ISldWorks instance at 0x2272032168592>' object ha` |
| SolidWorks RPC drop | 17:49 | `pywintypes.com_error: (-2147023174, 'El servidor RPC no est? disponible.', None, None)` |
| SolidWorks restart | 17:49 | `Restart SolidWorks` |
| second turn frozen, frames patched | 19:02 | `Replace frozen second turn with the first turn's frames` |

**Interventions.** Messages the user typed: 2 in all (the prompt, then "Send" at 15:49 UTC). Typed after "Send": 0. Tool calls refused by the user: 0. Permission approvals leave no trace in the transcript, so none can be counted or excluded here.
None: nothing was typed after "Send" except the harness's own notifications.

## Files

- [`build/`](build/): the 12 part specs (`radial5-<part>-v1.txt`) and their SLDPRT files, `radial5-engine-v1.assembly.txt` and `.SLDASM` (the version that failed interference), `radial5-link-rod-v2.delta.txt` and `.SLDPRT`, `radial5-engine-v2.delta.txt`, `radial5-engine-v2.assembly.txt` and `.SLDASM` (the final), `radial5-engine-v2.gif` (sharp) and `radial5-engine-v2-lowres.gif` (the session's own, with the repaired second turn).
- [`final/showcase-first-reply.md`](final/showcase-first-reply.md) and [`final/showcase-send-reply.md`](final/showcase-send-reply.md): the session's first reply and its closing reply to "send", verbatim.
- [`stats.py`](stats.py) and [`stats.md`](stats.md): the script and its output.
- [`PROMPT.md`](PROMPT.md): the prompt taken apart. [`trials/`](trials/) and the other files in [`final/`](final/): the earlier runs that led to it.

## What worked

- **The prompt carried the whole run.** No correction, change turn or clarification was typed after "Send".
- **EXPECT as the gate.** Each part reported pass or fail against bbox, counts and volume, and the session re-derived volumes by hand and on a grid, which is how the link-rod builder's wrong profile was traced. The assembly's interference check at 0/90/180/270° caught the shank clash that nobody had seen.
- **One subagent per part, in order, and one for the assembly.** The main session held the specs and the reports; builders were told to build the spec and report each deviation.
- **Deltas, not restarts.** The clash cost one part and one assembly delta (8.5 min), not a rebuild of everything.

## What to change next time

- **Re-check on the written specs.** The first reply's sweep ran on a narrower shank than the one the specs then drew. The skill now says to rerun sweep and clearance checks on the shapes in the written specs when they differ from the checked ones (0.6.4).
- **Renderer.** The gen_py failure, the frozen second turn and the soft frames are fixed in 0.6.4 (dynamic dispatch, wrapped angle, print capture). The SolidWorks RPC drops are not: they cost 53 min once, and the re-render for this package lost a SolidWorks instance the same way during the explode steps. A render that dies loses every frame, and nothing saves partial progress. Restart SolidWorks before a long render.
- **Render time.** The render was 127.4 of 239.4 min (53%) of the run's wall clock. This was not investigated; the time goes to a full assembly rebuild per frame.
- **Interventions are not counted.** The transcript holds what the user typed, not the permission approvals, so this run's "none after Send" excludes approvals by construction.
