Status: proposed 2026-12-18 · rev 1 (audited by seat #5)

---
## Plan 11 · Cut the skill, then measure the saving before any full run · rev 1
**You'll be able to:** know from measurements, before spending a full run, whether the skill makes the radial prompt cheaper than stock (29.1 M tokens), and get the clean 0.6.4-style GIF back.
**Runs:** 2 worker runs, then your checkpointed run · **Needs from you:** Q1 and a go; SolidWorks open before run 2

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | cut-skill (0.8.0, no CAD) | sonnet/medium | ~30 | on go + Q1 |
| 2 | ab-measure (CAD) | sonnet/medium | ~30 | after 1 merged; you open SolidWorks |
| 3 | checkpointed run (you) | Opus main | — | only if run 2 passes its gate; needs a push |

### Where run 3 (0.7.0) spent 64.8 M (measured, transcript 02adfd62)
- **Main 24.1 M:** a shadow 3D model in Python (sweeps, volumes, explode sim; +170 K context, re-approval after Send) and ~43 orchestration messages at ~300 K.
- **Parts 26.9 M:** 3 failed attempts (faces that only touch) 9.0 M; ~170 overhead calls (Read, ToolSearch, new/close/save, get_status, list_*).
- **Assembly 13.8 M:** 196 calls, ~2 per message, context to 246 K.
- **GIF worse:** cutaway hides parts, orbit jumps the zoom, last frame ≠ first. All 0.7.0 additions.

### Deleted (verdicts unchanged from seat #4's audit)
- Pre-reply sweep against every neighbour, "rerun sweeps on written specs", explode-clearance rule → a short mechanism-only check before the reply; clearance = CAD `check_interference` at the DRIVER angles (already in EXPECT).
- EXPECT volume "by hand" → only where `geometry.py` computes it; elsewhere reported, ungated.
- "Numeric work in a script file"; "propose 3–5 unasked details, on by default" (→ offered, off).
- `cutaway`, `orbit`, `--preview` (code, docs, lint, tests).
- Whole repo shipped as the plugin → only the skill.

### Changed (general to any assembly)
- Features that meet overlap or clear by ≥ 0.2 mm; never only touch.
- Builder handoff: spec text in the prompt; no `get_status`; `list_*` only after a failure; independent calls in one message; material + save + close together; `model: sonnet`.
- Main: builders in the foreground, one call each, no text between them.
- Assembly: ≥ 3 independent calls per message; PLACED coordinates to 6 decimals.

#### 1 · cut-skill
**Builds:** the deletions and changes above in `SKILL.md`, `build-spec.md`, `lint_spec.py`, `make_gif.py`, tests; plugin source narrowed to the skill (marketplace `source` to a sub-folder or another documented way); 0.8.0. ✎
**Done when:** pytest, lint on `showcase/radial/build/*.txt` and `claude plugin validate --strict` pass; `grep` finds no cutaway/orbit/preview in the skill; a listing of the plugin source shows only the skill, manifest, LICENSE, README. ✎ (no install: the marketplace pulls from GitHub, so the cache changes only after a push)

#### 2 · ab-measure
**CHECK FIRST:** SLDWORKS.exe is running; main has 0.8.0. ✎
**Builds:** nothing; measures, following the 0.8.0 handoff from the repo's skill folder: ✎
- (a) three run-3 parts from their specs in `radial test 0.7\` (front-case, master-rod, head), a Sonnet builder subagent each; tokens/messages vs run 3 (2.54 M/27, 2.29 M/25, 2.79 M/29);
- (b) `radial5-engine-v1.assembly.txt`, tokens/messages/calls vs 13.8 M/99/196;
- (c) the GIF with the cleaned renderer.
**Done when:** old-vs-new table in `.overcoder/ab-measure.md`; the GIF, which you judge against 0.6.4. ✎
**Gate:** projection = main 7 M (estimate, unproven: the checkpoint measures it) ✎ + run 3's parts × measured ratio + assembly measured ≤ 23 M (80 % of stock). Fail → stop, report, the next cut comes from the table.
**Cost of this run itself:** est. 10–18 M (unproven). ✎

#### 3 · checkpointed run (you)
Push, `claude plugin update`, then the same prompt in a new empty folder with **SolidWorks closed**: the skill writes specs and stops to ask for SolidWorks. I measure the main and re-project. ≤ 23 M → you open SolidWorks and say go. Over → stop. ✎

**Q1** Drop the 0.6.2 separate-pins rule (pins integral unless asked)? *I'd pick drop: ~4 M per radial-type run (1 builder, 9 instances, 18 of 44 mates); the explode works with integral pins.*

**Defaults:** builders on Sonnet · time compared, not gated · no change justified by the radial example alone
**Cut by ponytail:** Q2 (push) moves to run 3, where it is first needed; the GIF frame-diff and first=last checks (your look is the gate, and they prove the same thing); the plugin install in runs 1–2 (needs a push; the source listing proves the package).
**Go:** clears runs 1–2 and run 1's merge into main. Run 3 is yours, after run 2 passes and a push you clear.

ctx 32%
---
