# Handoff · 2026-12-15

For the next overseer session (seat #3). Read STATE.md first; this note covers what STATE does not.

## Where things stand
- **main** is at plugin 0.6.4.
  - Pushed: everything up to 9794829 (gif-package merge, plan 7).
  - Local, not pushed: plan 8 draft, radial results, control comparison, cost investigation, plan 9, this handoff.
  - Push them with the next run's push, or on the user's word.
- **The plugin is disabled** on this machine: the user disabled it for the control run. Re-enable it before any skill run:
  ```powershell
  claude plugin enable vibe-modelling-skill@vibe-modelling
  ```
  The installed cache is still 0.6.3. After plan 9 is pushed:
  ```powershell
  claude plugin marketplace update vibe-modelling; claude plugin update vibe-modelling-skill@vibe-modelling
  ```
- **Plan 9** (lean skill 0.7.0) is drafted and waits for tokens and a go. Plan 8 is superseded and folded into it.
- **Untracked:** `showcase/radial/plan6-run2.md`, the showcase session's own write-up. Its GIF link points to the deleted `Showcase Test\`. Its content is now in METHOD.md. Ask the user before deleting it.

## What we learned (don't re-derive)
- **The cost formula:** cost ≈ Σ messages × context per message; cache reads are 96–99% of tokens. The control was cheap because it made few calls, not because it was one agent.
- **Skill run cost split:**
  - main session 28 M, of which the parts-phase orchestration is 14 M;
  - part builders 19 M;
  - assembly 12.4 M;
  - delta 3.9 M.
- **Every builder** loaded 100 tool schemas (+47 k context per call).
- **60 of the 103 mate lines** hold static parts.
- **The render** rebuilds SolidWorks for every frame, at 17–27 s each.
- **The control (no skill)** won on time, tokens and look. It has 0 mates (its motion is only in Python) and left collisions. Its approach to the GIF (STL meshes plus a numpy rasterizer, with a cutaway) is worth borrowing, with poses read from SolidWorks.
- **Isolation:** the showcase session ran inside the repo (outputs in a subfolder) and read the repo's memory note. METHOD.md still says "empty folder"; plan 9 run 1 fixes that. A fair test runs in an empty folder outside the repo.

## Files
- **Evidence:**
  - `showcase/radial/stats.md` (the skill run);
  - `.overcoder/control-comparison.md` (both runs);
  - `.overcoder/radial-results.md` (post summary and time breakdown).
- **Reasoning:** `docs/investigation-cost.md` (options A–E, ranked waste) and `docs/investigation-v05.md` (older; most items are closed or cut).
- **Transcripts:**
  - skill run: `~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-vibe-modelling-skill/b9a30289-dadc-4dda-a81d-a0c23af4c8fa.jsonl` plus `subagents/`;
  - control: `~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-no-skill-radial-test/3202bc5a-4776-4e64-8290-823d50f7fd1c.jsonl`.
- **Control outputs:** `D:\Documentos\Proyectos\Proyectos SolidWorks\no-skill-radial-test\` (cad/, render/, radial_engine.gif). It is outside the repo; leave it.

## Next steps, in order
1. On the user's go: dispatch plan 9 run 1, then run 2 (SolidWorks free), merge each, and push after run 2.
2. Tell the user to re-enable and update the plugin, then run run 3: the same prompt in a new empty folder outside the repo, then "Send".
3. Run `showcase/radial/stats.py` on the run 3 transcript, add a third column to `control-comparison.md`, and judge it against plan 9's pass line.
   - `stats.py` may hard-code the skill run's paths or phases; if so, a small edit in that analysis step is fine.
4. If run 3 misses, follow plan 9's "If it misses".
