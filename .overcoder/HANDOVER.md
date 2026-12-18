# HANDOVER · 2026-12-18 · local_6b0ef72b-3ef7-4d8e-95bc-d880185a8684
Successor: #5
Plans: .overcoder/plan-11.md (proposed, NOT shown for a go yet)
In flight: none
Next action: audit plan-11 with a full ponytail pass (the user asked for an independent audit of it), revise it, then send it to the user with Q1 and wait for their go.
Pending: plan-11 runs cut-skill → ab-measure → user's checkpointed run (only if the gate passes)
Waiting on the user: Q1 answered: drop the pins rule; the test prompt asks for separate pins (plan-11 updated). Push of 3 local commits (open items + run-3 records): not asked yet; push only with their yes.
Cleared by the user: nothing for plan-11.
Only in my context:
- User's verdict on run 3's GIF: "much worse": jumps, parts suddenly disappear, the camera pan covers the important parts, "looks AI made". The 0.6.4 GIF is the bar.
- User rules (also in memory skill-changes-only-when-sure-cheaper): no fix-round rabbit hole; a full run only when sure to use fewer tokens than stock; deletions at quality cost OK; changes must improve the pipeline, not the example; order: audit → reason what → how → write.
- cutaway/orbit/preview were MY additions (from the stock run's look) and caused the GIF regressions; nobody else argued for them.
- My plan-10 estimate (≈ $10 / 25 M) was off 2.5×; the predecessor's study estimates are equally unproven. Trust only transcript measurements.
- Builders in run 3 ran on Opus because SKILL names no model (Agent calls had model None).
- Run 3 main read `build-spec.md` fully and listed showcase/ and docs/ from the plugin cache (the plugin ships the whole repo).
- The checkpoint idea in plan-11 run 3 relies on behaviour seen in run 3: with SolidWorks closed, the main writes specs and stops to ask for SolidWorks.
- Weak spot to check: run 2's A/B mixes two changes (Sonnet builders vs run 3's Opus, plus the new rules); acceptable because the next run uses both, but the ratio can't be split.
Don't redo: run 3 stats (control-comparison.md § Run 3, scratchpad script can be rewritten in ~40 lines); link-rod v1 volume (SolidWorks 3965.831 = geometry.py); fixed parts explode in make_gif (yes, render-robust checked); `select:` lists work (74 K builder context).

## Map (tag: [ran] [read] [told])
What it is: Claude Code plugin/skill `vibe-modelling-skill` (0.7.0 pushed) — design reply → build specs → Sonnet/Opus subagents build in SolidWorks 2020 via hjbaard MCP → make_gif.py renders. [read]
Run/check: `uv run --with pytest pytest tests` (42 pass) [ran]; `python skills/vibe-modelling-skill/scripts/lint_spec.py <spec>`; `claude plugin validate --strict .`; renders need SolidWorks (one instance, not in parallel). [ran]
Files: skills/vibe-modelling-skill/{SKILL.md 317 lines, build-spec.md, scripts/geometry.py, lint_spec.py, make_gif.py}; tests/; .claude-plugin/{plugin.json, marketplace.json source "./"} [read]
Evidence: run 3 transcript ~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-radial-test-0-7/02adfd62-….jsonl + subagents/; outputs D:\Documentos\Proyectos\Proyectos SolidWorks\radial test 0.7\ (specs, SLDPRT, GIF, frames) [ran]
Main flow: prompt → first reply (approval) → "Send" → specs + lint → one builder per part → assembly builder → make_gif.py <assembly spec> [read]
Invariants and traps: radial showcase specs in showcase/ are a record, never edited; 4 legacy engine specs fail the mid-plane lint on purpose; the user also edits on GitHub (fetch + merge before push). [read]
Thin: hjbaard MCP internals; whether a plugin can exclude repo folders (cut-skill may need to move the skill into a sub-folder). [told: none]
