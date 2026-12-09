Status: done 2026-12-09 · rev 2 (+ gif-skill)

---
## Plan 5 · Showcase 2 prompt: radial engine · rev 2
**You'll be able to:** post one polished prompt for a detailed 5-cylinder radial engine, with a guide (`showcase/radial/PROMPT.md`) that takes the prompt apart: why each phrase is there, what is always worth saying, what to leave to the skill. Behind it, a skill tuned on what real agents answered, pushed, and proven to give that answer with the vanilla skill.
**Runs:** 3 (one is a follow-up in a warm session) · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| ✎1 | prompt-trials | opus/high + opus subagents | ~25 | on go, alongside gif-look (no CAD, different files) |
| 2 | subagent-pilot | sonnet/medium | ~20 | after gif-look frees SolidWorks |
| ✎3 | skill-tune (message to run 1's session) | opus/high | ~30 | after 1 and 2 merge |

#### ✎1 · prompt-trials
**Builds:** fresh Opus agents, each given only SKILL.md and one prompt, in two rounds.
- **Round 1, first reply only.** Four drafts, one agent each:
  - **V1 baseline:** "Model a 5-cylinder radial engine I can animate and explode: the crankshaft turns and all five pistons follow. About 200 mm across, finned cylinders."
  - **V2:** V1 + "Strict."
  - **V3:** V2 + concrete detail asks ("display model: add the non-functional detail a real engine shows: cylinder-head fins, pushrod tubes, bolt heads, fillets and chamfers")
  - **V4 minimal:** "Model a radial engine I can animate." This measures what the skill fills in by itself.
- **Re-roll:** the strongest draft runs once more, to see how much answers vary.
- **Round 2, "send":** the two strongest first replies get "send", producing full specs, which are linted.

Everything is saved word for word in `showcase/radial/trials/`. Then the analysis goes in `showcase/radial/trials/ANALYSIS.md`:
- strengths and weaknesses per draft;
- what each phrase changed;
- where the skill held back detail (Ceiling at about 25 features, edge treatment off by default, the "visual judgment" ban);
- an **ideal first reply and spec outline**, put together from the best parts: the bar for run 3.

**Done when:** 5 first replies and 2 spec sets are saved and linted, and ANALYSIS.md has the ideal reply plus a ranked list of skill weaknesses and prompt lessons.
**Why Opus:** the showcased session is Opus, and the analysis is judgment work.

#### 2 · subagent-pilot
Unchanged from rev 1: two test-run-3 parts, each built by its own Sonnet subagent through the MCP; done when both match their EXPECT. Its SKILL.md line moves to run 3, so the runs never edit the same file.

#### ✎3 · skill-tune
**Builds:** in run 1's session, so the context stays warm:
1. SKILL.md changes that close the gaps between the trial answers and the ideal reply. They stay general: no radial-specific rules, lessons as rules, never stories.
2. The subagent handoff line, if run 2 passed.
3. The full check: tests, lint, `plugin validate --strict`, and the final prompt run twice, fresh, on the tuned skill (first reply + send) with both results judged against the ideal.
4. `showcase/radial/PROMPT.md`: the prompt, a breakdown of it, always-mention and leave-out lists, good prompting practice for this skill, with evidence from the trials.
5. README link.

**Done when:** both final runs meet the ideal reply's bar, the suite passes, and PROMPT.md exists.

**Defaults:**
- **No artificial feature cap.** Detail comes from the prompt if the vanilla skill allows it. If the skill blocks it (Ceiling at about 25 features, edge treatment off below strict, banning "looks"), run 3 loosens that rule in general terms. For example: display models may carry non-functional detail if each piece is named concretely; long feature trees go to per-part subagents instead of being split into stages.
- **No rewind.** Agents can't be primed, rewound and re-asked. Re-rolling with identical, fresh agents (same SKILL.md first, then the prompt) gives the same result, cleaner. Their shared prefix is cached, so each extra roll mostly costs output.
- **Push:** after I've read the SKILL.md diff myself. If a change alters behaviour beyond what the trials showed, I ask you before pushing.
- The gif-look investigation's proposals stay a separate plan. Run 3 only acts on what the trials show.

**Cut by ponytail:** a second re-roll (two samples of the strongest draft show the variance); sending all 5 first replies (2 spec sets show the spec side; first replies show the prompt effects); a separate analysis run (run 3 continues run 1's session); a third final check (two fresh runs show consistency)
**Go:** clears runs 1–3, their merges into main, and the push after run 3 (with the SKILL.md diff check above).

ctx 51%
---
