# Handoff · 2026-12-15 (rev 2)

For the next overseer session (seat #3). Read STATE.md first; this note covers what STATE does not.

## Where things stand
- **main** is at plugin 0.6.4.
  - Pushed: everything up to 9794829 (plan 7).
  - Local, not pushed: plan 8, radial results, control comparison, cost investigation, plan 9, the optimal-skill study, this handoff.
  - Push them with the next run's push, or on the user's word.
- **The plugin is disabled** on this machine: the user disabled it for the control run. Re-enable it before any skill run:
  ```powershell
  claude plugin enable vibe-modelling-skill@vibe-modelling
  ```
  The installed cache is 0.6.3.
- **No build runs are planned.** The user asked for a study, not runs, and wants usage spent only where it pays. Plan 9 is on hold, and plan 8 is superseded.
- **The next step is the user's:** pick upgrades from `docs/study-optimal-skill.md`, then re-plan.
- **Done:** `showcase/radial/plan6-run2.md` was deleted at the user's request.

## The decisions that bind the next plan
- **The skill must beat or match the stock run** on price and tokens, and give a better result.
  - Stock Opus: 46.5 min, 29.1 M tokens, $11.60 (API list equivalent).
  - Skill 0.6.3: about 122 min, 63.5 M tokens, $20.63.
- **No run that probably uses more tokens than the stock run.** The single-agent option (B) is dropped: *est.* about 45 M tokens and about $15.
- **Option C needs a baseline.** A Sonnet main session needs a **stock Sonnet run** to compare against.
  - A Sonnet session can still start Opus subagents (the Agent tool's `model`, allowed when a skill asks for it), but the lean design uses only Sonnet or Haiku builders.
  - Subagents cannot start subagents, so a "foreman" builder is impossible.

## What we learned (don't re-derive)
- **Cost ≈ Σ messages × context.** Cache writes are a third of the bill: every new subagent writes about 105 K tokens, and main sessions write 1-hour caches at 2× input.
- **The top savings, estimated:**
  - W1: stop re-checking passing parts, ~$3;
  - W2: a `select:` tool list for builders, ~$2–3;
  - W5: ship `linkage.py`, which also removes the clash-and-rebuild, ~$2;
  - W3: mate only moving parts, using fixed repeated sub-assemblies like the stock run's `cylinder_set` × 5, ~$1.8;
  - W4: a fast, resumable renderer in which SolidWorks only poses the assembly and Python draws, 45 → ~10 min.
- **Lean A, estimated:** about $10, about 25 M tokens, 50–60 min. Down to about $7.5 with a Sonnet main session, or about $3.5–6 with Haiku builders (quality unproven).
- **The stock run's strengths to absorb:** realistic colours, display detail from a reference look, a two-sketch loft, a cutaway, preview frames, kinematics first.
- **The project's edge:**
  - a shipped renderer (stock spent $3.48 and about 20 min writing one);
  - the spec format, which lets cheaper models build;
  - the DRIVER method (stock thought motion in CAD was impossible);
  - lint, geometry and stats.
- **Prices** (from the `claude-api` skill), per million tokens:
  - Opus 5.5: $4 / $20, cache read $0.20.
  - Sonnet 5.5: $2 / $10, cache read $0.10.
  - Haiku 5.5: $0.10 / $0.50 for prompts up to 100 K, $0.50 / $2.50 above.
  - Cache writes: 1.25× input (5 min) or 2× (1 hour).

## Files
- **Study:** `docs/study-optimal-skill.md`. It holds every upgrade, the prices and the verification ladder; start here.
- **Evidence:**
  - `.overcoder/control-comparison.md` (both runs);
  - `showcase/radial/stats.md` (the skill run);
  - `docs/investigation-cost.md` (the cost split);
  - `.overcoder/radial-results.md` (post summary).
- **Transcripts:**
  - skill run: `~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-vibe-modelling-skill/b9a30289-dadc-4dda-a81d-a0c23af4c8fa.jsonl` plus `subagents/`;
  - stock Opus: `~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-no-skill-radial-test/3202bc5a-4776-4e64-8290-823d50f7fd1c.jsonl`, which ends at 11:57:34 UTC.
- **Stock outputs:** `D:\Documentos\Proyectos\Proyectos SolidWorks\no-skill-radial-test\` (outside the repo; leave it).
- **How to price a transcript:** sum the usage per unique message id. For each, take `cache_creation.ephemeral_5m/1h_input_tokens` and multiply by the model's rates above.

## Next steps, in order
1. The user picks upgrades from the study, or asks for a plan from it.
2. Re-plan, cheapest checks first (study § 8):
   - count tokens, no CAD;
   - small CAD tests;
   - then full runs, each only if the step before it passes: stock Sonnet, lean A, lean A on Sonnet.
3. Before any skill run: re-enable and update the plugin, and use an empty folder outside the repo.
