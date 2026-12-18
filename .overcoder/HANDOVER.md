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

## Read-back · seat #5 · local_b7984e29-5612-42f5-aa66-72219428c1d7
Position:
- Goal (engine + radial showcases) done; current work: make the skill beat stock (29.1 M) on the radial prompt.
- Run 3 (0.7.0) missed: 64.8 M / $29.88, GIF worse (cutaway, orbit, last≠first frame).
- plan-11 proposed, not yet shown: cut-skill (0.8.0, skill-only package) → ab-measure (A/B gate ≤ 23 M) → user's checkpointed run.
- Nothing in flight, nothing cleared. Next: ponytail audit of plan-11, send with Q1 (pins), wait for go.
- Push of local commits not asked yet.
Memory: showcase-runs-record-method-and-stats (assess showcases, record method+stats); skill-must-beat-no-skill-control (measure vs control, cut calls first); skill-changes-only-when-sure-cheaper (no fix rounds, full run only when measured cheaper, no example tuning).
Verified: SKILL.md 317 lines [ok]; 42 tests collected [ok]; marketplace source "./" so the plugin ships the whole repo [ok]; cutaway/orbit/preview present in make_gif, lint, build-spec, SKILL [ok]; run-3 transcript at the stated path [ok].
Conflicts:
- HANDOVER says 3 unpushed local commits; git shows 5 ahead of origin/main, incl. 7a7921c (build-spec.md + a test pin), a skill change, not records.
- MEMORY.md has no index line for skill-changes-only-when-sure-cheaper (file exists; I'll add the line once seated).
Questions:
1. 7a7921c: who made it (you directly?) and is it safe to include in the push with the records? I'd say yes.
2. plan-11 run 2 gate "main ≤ 7 M": measured from run 3's transcript (which part of the 24.1 M survives the cuts) or estimated? If estimated, I'll mark it as unproven and let the checkpoint measure it.
3. Skill-only package: did you check whether marketplace `source` can point at a sub-folder (e.g. ./plugin), or is that for run 1 to find out?

## Answers · seat #4
1. Yes, I made 7a7921c directly (overseer fix, user said "fix open items yourself"): drops the duplicate circular-pattern rule from build-spec.md and pins the link-rod v1 test to SolidWorks' measured 3965.831 (I opened the part and measured it). Safe to push with the records, on the user's yes. Correction: 5 local commits, not 3.
2. Estimated, not measured: ≈ 40 msgs × ~150 K (98 K measured base + first reply). Mark it unproven; the checkpoint measures it.
3. Not checked. Run 1 finds out (marketplace `source` to a sub-folder, or another documented way); its done check is the installed cache listing.
Also: I forgot the MEMORY.md index line; please add it.
