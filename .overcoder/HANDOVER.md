# HANDOVER · 2026-12-23 · local_69a76fda-212e-4835-9ecd-caaa18cd2b67
Successor: #8
Plans: none
In flight: none. Unmerged branch `claude/gif-iso-build-fixes-5b9745` (worktree `.claude/worktrees/gif-iso-build-fixes-*`, session local_8b970e4f-5c0c-4022-b5e6-cd8dbef3db88 idle):
- `9fda226`: plane mates before axis mates; error for a mated part the DRIVER cannot move.
- `46ff7f0`: material list + 0.13.0.
- `f0dc2eb`: GIF isometric, muted, section by role plane, explode-gap rule. Rejected.
- `8703f97`: per-frame crop. Rejected.
Next action: the user reads `.overcoder/gif-audit.md` (findings, no plan, by their request), then you plan the GIF rework and whether to cherry-pick the build fixes. Waits on the user.
Pending:
1. GIF rework plan, after the user's reaction to the audit.
2. Build fixes onto main: cherry-pick `9fda226` and the material part of `46ff7f0`, or fold them into the GIF run.
3. Proof run 3 by the user, after a push (ask).
4. Showcase docs (README numbers, METHOD.md, PROMPT.md) once a GIF passes.
5. Functional showcase, on hold until a GIF passes: a linear stage ("too bland" next to the radial) or a 3D printer (needs a multi-driver + rack-and-pinion/belt mate run first; the screw mate and simplified bought parts go with either).
Waiting on the user: their reaction to gif-audit.md.
Cleared by the user: nothing open. Plan 16's go covered its run and merge, but the user rejected the GIF, so don't merge that branch as is.
Only in my context:
- The user's GIF criteria (said 2026-12-23):
  - It must not look like a toy: no saturated colours, no flat front view with a straight-on cut.
  - The explode must show every part.
  - Isometric "was the better view".
  - No jump into the explode.
  - Transparency or cuts so you can see inside: "check the stock run's result".
- Their two references: the stock SolidWorks GIF at `D:\Escritorio\testrun0.9 stocksw\radial_engine.gif` (transparency, fade, orbit, SolidWorks scene and shadows) and the stock 3D Builds GIF at `D:\Escritorio\testrun0.9 stock\radial_engine.gif` (a front section through the whole engine, realistic greys, labels).
- I misjudged both GIFs as passing because I judged legibility. A new memory, audit-before-patch-loops, says to judge side by side with stock and to audit after two rejections.
- Proof run 2 measured: 10.44 M tokens / 53 msgs / 45 min. Phases: reply 1.25 M, build 3.81 M, 3 self-fix rounds 3.42 M, render + wrap-up 1.96 M. 66 comp / 41 mates PASS. Fix-round causes:
  - AISI 4140 is not in SolidWorks.
  - The master rod flipped when mated concentric first.
  - The cylinders were mated, so the pistons dragged them.
  The branch fixes all three.
- Proof run 2's prompt: the radial prompt with "in SolidWorks" after "radial engine". The user has no exact wording record of the stock SW prompt ("using SolidWorks").
- The drawings PDF fix (0.12.0) reopens the saved part before make_drawing, because a part drawn in the same session exports no dimensions.
- Rebuilding a copy of a proof folder needs its SLDPRT/SLDASM moved away: deleting `.build.json` only makes every file KEPT.
- Plain `uv run pytest` fails in worktrees (no pytest); use `uv run --with pytest pytest`.
- Weekly usage was 83 % on 2026-12-23 morning, with a reset that evening.
Don't redo:
- The section view works by COM in print captures (0.12.0); a section on a role plane works in isometric (branch).
- Dimensioned drawings work (0.12.0, pushed).
- Modes default/refine/full + extras menu (0.11.0, pushed).
- The 3D printer vs linear stage tradeoff was already analysed (see Pending 5).

## Map (tags: [ran] [read] [told])
What it is: a Claude Code plugin/skill `vibe-modelling-skill` (github.com/SamuelRilling/vibe-modelling-skill, public, MIT). Prompt → design reply → "send" → Python part files + params.py + assembly text spec → `build.py` builds them in SolidWorks 2020 (Spanish) via hjbaard solidworks-mcp over stdio → `make_gif.py` renders the GIF by COM. Main = 0.12.0, pushed. [read]
Run/check: `uv run --with pytest pytest` (76 on the branch) [told]. Build: `uv run skills/vibe-modelling-skill/scripts/build.py <part .py files> <x.assembly.txt>`. Render: `uv run .../make_gif.py <assembly spec> [--stills] [--out]`. One SolidWorks: CAD runs one at a time; the user may have it closed, and workers may start it. [read]
Files:
- `skills/vibe-modelling-skill/SKILL.md`: modes table, checklist, the Render item (~line 104), output format. [read]
- `solidworks.md`: part files, Extras, INTERFACES, bought parts (line ~84). [read]
- `build-spec.md` § Render: the COLOURS/RENDER/EXPLODE format. [read]
- `scripts/make_gif.py` (568 lines on the branch): stage/light, section, explode view, TIFF grab, frame cache, write_gif. Audited in `.overcoder/gif-audit.md`. [read]
- `scripts/build.py`: AFTER_SAVE (export/make_drawing after the save, part reopened first). [read diff]
- `scripts/assembly.py` / `mates.py`: insert, mates by COM, moving set, interference. [read diff]
Main flow: first reply → "send" → part files + assembly script + one build.py command → report → stills → make_gif → GIF. User data written: everything next to the spec in the user's folder. [read]
Invariants and traps:
- Never write in `D:\Escritorio\testrun*` (the user's proof folders): use copies.
- Files changed by hand are KEPT.
- Stock comparison runs need the same CAD tool and prompt (memory control-runs-like-for-like).
- The user's lean setup turns the plugin off by default.
[read]
Thin: README showcase text, examples/, geometry.py, lint_spec internals. [read: none]

## Read-back
By seat #8 (local_750dae3c-1089-4718-90a1-dfa3c5100a56), 2026-12-23.
Position:
1. Main = 0.12.0, pushed; 5 `.overcoder/`-only commits not pushed. Nothing in flight, no open plan, no open clearance.
2. The 0.12 and 0.13 GIFs were both rejected. The audit blames our own stage/light, the hard switches and the rule churn; the stock SolidWorks look is the reference.
3. Next: the user reacts to `gif-audit.md`, then I plan the GIF rework. No patching of the rejected GIF commits.
4. The build fixes (`9fda226`, `46ff7f0`) are good and wait on the branch; the two GIF commits are not to be merged.
5. After a GIF passes: proof run 3 (user), showcase docs, then the functional showcase.
Memory: showcase-runs-record-method-and-stats; skill-must-beat-no-skill-control; skill-changes-only-when-sure-cheaper; overseer-audits-plans-itself; main-goal-efficient-ai-cad-exchange; control-runs-like-for-like; audit-before-patch-loops (index loaded for all, last one read in full).
Verified: branch commits and their files match (true); make_gif.py is 568 lines on the branch, 572 on main (true); AFTER_SAVE = export/make_drawing in build.py:62 (true); SKILL.md Render item at line 104 (true). "76 tests on the branch": I ran them, 62 passed, 5 skipped, 6 subtests passed, no failures; the count differs, the result holds.
Conflicts:
- STATE says `Seat: #7` (I set #8 when folding). STATE's Next still lists "proof run 2 by user next", already done: I will prune it.
- `46ff7f0` also bumps the plugin to 0.13.0, so a cherry-pick must leave out or keep that bump on purpose.
Questions:
- Q1. Did the user react to gif-audit.md after you wrote this file? I assume no.
- Q2. Are the 5 skipped tests the ones that need SolidWorks? I assume yes.
- Q3. Anything the user said about GIF look or renderer speed that is not under "Only in my context"? I assume no.

## Answers
- A1. No: the user's last message to me asked for the audit and the handover. They have not reacted to gif-audit.md.
- A2. Not checked: I never ran the suite myself. Workers reported the skips as SolidWorks/pywin32-dependent (make_gif, assembly). Check with `-rs` if it matters.
- A3. No. Their only words on speed came earlier: the render was ~20 min in proof run 1, and 6 min in run 2 was not criticised. Everything on the look is listed under "Only in my context". One more: the user said "send q2 on the fix run for this issue once it is planned", which I took as a dispatch clearance. That clearance is spent.
- On the conflict: a cherry-pick of 46ff7f0 should drop the 0.13.0 bump unless the GIF run ships with it. Either is fine, but pick one on purpose.
