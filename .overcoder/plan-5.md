Status: proposed

---
## Plan 5 · Showcase 2 prompt: radial engine
**You'll be able to:** choose the showcase prompt from two tested drafts. You'll see what v0.5 returns for each (first reply + specs), and know that the build setup (main session plus one subagent per part) works in SolidWorks.
**Runs:** 2 · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | prompt-trials | sonnet/medium + 2 opus subagents | ~20 | on go, parallel with gif-look (no CAD, different files) |
| 2 | subagent-pilot | sonnet/medium | ~20 | after gif-look frees SolidWorks |

#### 1 · prompt-trials
**Builds:** two fresh Opus subagents. Each gets only SKILL.md and one draft, then "send". Their first replies and specs are saved word for word in `showcase/radial/trials/A|B/`. The specs are linted, and a comparison goes in `showcase/radial/trials/README.md`: unique parts and instances, whether stacked rods were proposed, features per part (max 25), shared names, EXPECT completeness, mate count, explode steps, how long the first reply is, and anything the drafts got wrong.
- **A (normal):** "Model a 5-cylinder radial engine I can animate and explode: the crankshaft turns and all five pistons follow. About 200 mm across, finned cylinders, main moving parts only."
- **B:** A + "Strict." (strict mode settles edge treatment, positions and the explode order)

**Done when:** both trials are saved, linted and compared.
**Why opus subagents:** the showcase session itself will be Opus.

#### 2 · subagent-pilot
**Builds:** a session that gives each of two existing test-run-3 parts (piston, wrist-pin) to its own Sonnet subagent, one after the other. Each subagent gets the part spec plus the skill's handoff rules and builds through the MCP. If this passes, one handoff line goes into SKILL.md: "If you can start subagents, build each part in its own subagent (its spec and these rules only), one at a time; mate the assembly in the main session."
**Done when:** both parts built by subagents match their EXPECT, the subagents used the MCP themselves, and the main session's context use is noted.

**Defaults:** trial files live in `showcase/radial/` · no version bump: the line ships in 0.5.1, which isn't pushed yet · prompt polish happens here with you after run 1, before any generation
**Cut by ponytail:** mating in the pilot (the main session's mating is already proven; the pilot only tests subagent part builds); a third trial (two drafts answer the normal-vs-strict question); a 0.5.2 bump
**Go:** clears runs 1 and 2 and their merges into main (no push).

ctx 49%
---
