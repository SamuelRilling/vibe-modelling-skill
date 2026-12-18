Status: approved 2026-12-18 · rev 2 · runs 1–2 built and merged, gate PASS (16.0 M); run 3 is the user's checkpointed run

---
## Plan 11 · Cut and split the skill, then measure the saving before any full run · rev 2
**You'll be able to:** install the skill three ways (SolidWorks skill for any agent as the main release, Claude Code plugin that ships only the skill, a general version without SolidWorks), and know from measurements, before a full run, whether the skill beats stock (29.1 M tokens) on the radial prompt with a GIF as clean as 0.6.4.
**Runs:** 2 worker runs, then your checkpointed run · **Needs from you:** a go (after the usage reset); SolidWorks open before run 2

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | cut-split (0.8.0, no CAD) ✎ | sonnet/medium | ~40: 6 files + one packaging lookup | on go |
| 2 | ab-measure (CAD) | sonnet/medium | ~30 | after 1 merged; you open SolidWorks |
| 3 | checkpointed run (you) | Opus main | — | only if run 2 passes; needs a push you clear |

### Audit (seat #5, own read of SKILL.md, build-spec.md, README, scripts, investigation-v05)
Weak spots in rev 1, fixed here:
- ✎ Rev 1 put Claude Code-only rules (`select:`, `model: sonnet`, foreground subagents) into the core skill, against harness-agnostic. → SolidWorks and Claude Code rules move to `solidworks.md`; SKILL.md stays generic.
- ✎ Pins: your ruling drops the skill rule, but the prompt now asks for pins, so the pin builder stays in the projection (no ~4 M saving counted).
- ✎ Run 2 rebuilds from run 3's specs, so it measures the builder handoff only, not spec-writing rules (touching faces). The projection counts no retries; the 20 % margin under stock (5.8 M) is the retry allowance.
- ✎ The run-3 unit costs come from a script nobody re-ran: run 2 recomputes them first with the same counting.
- ✎ Run 3's RENDER line has `cutaway`/`orbit`, which 0.8.0 rejects: run 2 strips them from its copy.
- ✎ Release docs are stale: README says v0.6 and "Tested with sw_mcp"; build-spec.md names sw_mcp first.

Additions audited (kept): EXPECT feature counts become information, not a gate (engine showcase: 2 correct parts failed on counts alone; investigation-v05 item 2) · PLACED written to 6 decimals (run 3: one assembly follow-up for rounded positions) · faces never only touch (run 3: 3 retries, 9.0 M).

#### 1 · cut-split
**Builds**, in `skills/vibe-modelling-skill/` unless named:
- `SKILL.md`:
  - Detail level: replace "Also propose 3–5 visible details … not the scope." with "You may offer up to 3 visible details the user didn't name, one line each; they are off unless the user adds them." Delete the pin sentences ("At display detail, or with an EXPLODE, every pin …" to "… may keep pins integral.").
  - Assembly checklist, Render bullet: keep "translucent only where the inside must show"; delete the `cutaway`, `orbit` and `--preview` sentences.
  - Checks: replace the "Moving parts: sweep each …" bullet with "Moving parts: check the mechanism itself in a short script before the first reply (stroke, rod angles, each moving part inside its bore or guide). Clearance to other neighbours is the CAD's interference check at the DRIVER angles." Delete the paragraph "Sweep and clearance checks run on the shapes in the written specs …".
  - Scripts: delete "Numeric work (sweeps, volumes, tangent points) goes in a script file … one Checks line."
  - Design intent: add "Features that meet overlap, or clear by ≥ 0.2 mm: never faces, lines or points that only touch."
  - Build spec rules: EXPECT volume only where `scripts/geometry.py` computes it, otherwise omitted; feature count is information (a builder reports a different count with its mapping, never as a FAIL); the gate is bodies, bbox with coordinates, hole count, and volume when given.
  - Assembly spec: RENDER template without `[· cutaway …] [· orbit …]`; PLACED positions and rotations written exactly, to 6 decimals; EXPLODE "each far enough to clear its neighbours" → "distances picked from the part sizes, no clearance computation".
  - Handoff: replace the section's bullets with generic ones: build with whatever CAD tool is connected, one builder per part then the assembly, follow the feature order, check EXPECT, never edit the spec, stop and report instead of changing an interface dimension; "For SolidWorks through the `solidworks-hjbaard` MCP, read `solidworks.md` in this folder before the first build."
- New `solidworks.md` (≤ 45 lines): the current Handoff bullets (tool lists unprefixed, PASS/FAIL, PLACED inserted fixed with `set_component_transform`, render with `make_gif.py`), plus: builders call no `get_status` (the main checks once); `list_*` only after a failure; independent calls go in one message (inserts, transforms, mates of different instances; `set_material` + `save_part` + `close_part` together); `close_part` added to the part tool list. Section **In Claude Code**: tools load with one `ToolSearch` `select:` with the `mcp__solidworks-hjbaard__` prefix, sent in the builder's first message together with the Read of its spec; builders are subagents with `model: sonnet`, run in the foreground, one Agent call per message, no text between them.
- `build-spec.md`: the same EXPECT, RENDER, PLACED and EXPLODE changes; delete the `cutaway`/`orbit` bullets and the `--preview` sentence (keep `--out`); sequence → "turn, explode step by step, hold, collapse in reverse step order, loop"; drop "use `cutaway` below instead" from COLOURS; "For builder authors" points SolidWorks builders to `solidworks.md`; Tested builders: `solidworks-hjbaard` first.
- `scripts/lint_spec.py`, `scripts/make_gif.py`: delete `cutaway`, `orbit`, `--preview` (Options, `split_options`, `preview_poses`, `write_preview`; `frame_plan` returns turn, collapsed, explode). Tests: delete theirs; add one: a RENDER line with `· cutaway x` is a lint error.
- Plugin ships only the skill: find the documented Claude Code way (marketplace entry or plugin manifest path) to package `skills/vibe-modelling-skill/` alone. The skill stays at that path; no copies, no symlinks. If no documented way exists, stop that item and report it.
- README Install: three rows, main first: (1) SolidWorks skill, any agent: copy `skills/vibe-modelling-skill/`, needs the `solidworks-mcp` server; (2) Claude Code plugin: the two commands; (3) general version: copy the same skill folder without `solidworks.md` and `scripts/make_gif.py` (Q2 = a). Fix: Status 0.8, test command `uv run --with pytest pytest tests`, "Tested with" names hjbaard's `solidworks-mcp` (sw_mcp kept as earlier). Showcase section unchanged.
- `plugin.json` (and the marketplace entry if it carries a version) → 0.8.0.

**Done when:** pytest passes; `lint_spec.py` on `showcase/radial/build/*.txt` gives 0 errors; `claude plugin validate --strict .` passes; `grep -ri "cutaway\|orbit\|preview"` on the skill folder is empty; an install from the worktree as a local marketplace, with `CLAUDE_CONFIG_DIR` set to a temp folder (your own config untouched), lists only the skill's files in the installed plugin folder.

#### 2 · ab-measure
**CHECK FIRST:**
- `tasklist` shows SLDWORKS.exe; main has 0.8.0.
- Write a stdlib token counter (scratchpad, ~40 lines): per transcript, sum input + cache_creation + cache_read + output over assistant messages, each `message.id` once. Run it on run 3 (`~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-radial-test-0-7/02adfd62-….jsonl` and its `subagents/`): front-case 2.54 M / 27 msgs, master-rod 2.29 / 25, head 2.79 / 29 (passing try), assembly 13.8 M / 99 msgs / 196 calls, parts total 26.9 M of which 9.0 M failed tries. Any value off by > 5 % → use the recomputed values everywhere below and say so.

**Builds:** nothing in the repo. Copies run 3's specs and SLDPRT from `D:\Documentos\Proyectos\Proyectos SolidWorks\radial test 0.7\` to a new folder `…\Proyectos SolidWorks\ab-measure 0.8\` (run 3's folder is evidence: never written). In the copy of `radial5-engine-v1.assembly.txt`, strip `cutaway …` and `orbit …` from RENDER; nothing else changes. Then, following `solidworks.md` from the merged skill, as the main would:
- (a) front-case, master-rod, head: one Sonnet builder each, saving to `ab-measure 0.8\parts-new\`;
- (b) the assembly from run 3's part copies (not the rebuilt ones), one Sonnet assembly builder;
- (c) `make_gif.py` on the assembly copy.

**Done when:** `.overcoder/ab-measure.md` has the old-vs-new table (tokens, messages, calls, PASS/FAIL per part and assembly), the projection below, and the GIF path for you to judge against 0.6.4.
**Gate:** projection = main 7 M (estimate; your checkpoint measures it) + 17.9 M (run 3's passing parts) × the measured new/old ratio of the three parts + the measured assembly ≤ 23 M (80 % of stock). Break-even: with assembly A, the parts ratio must be ≤ (16 − A) / 17.9. Fail → stop and report; the next cut comes from the table.
**Cost of this run:** est. 10–18 M (unproven).

#### 3 · checkpointed run (you)
After a push you clear and `claude plugin update`: the prompt below in a new empty folder with **SolidWorks closed**. The skill writes the specs and stops to ask for SolidWorks; I measure the main and re-project. ≤ 23 M → you open SolidWorks and say go. Over → stop.
> Model a 5-cylinder radial engine, about 200 mm across, and make a GIF that shows it running, then its exploded view: the crankshaft turns and all five pistons follow. Display model: finned cylinders and heads, pushrod tubes, spark plugs and bolt heads. The wrist and knuckle pins are separate parts. ✎

**Q2** The general version (no SolidWorks, not a plugin)? **Answered 2026-12-18: (a).**
- (a) a README row: copy the same skill folder without `solidworks.md` and `scripts/make_gif.py`; SKILL.md only points to `solidworks.md` when a SolidWorks MCP is connected.
- (b) a release zip per version, built by a small script (publishing a GitHub release needs your yes).
- (c) a second committed folder (copies drift).

**Defaults:** builders on Sonnet · time compared, not gated · no change justified by the radial example alone · `showcase/radial/PROMPT.md` and the README quote change only after run 3 succeeds · official Claude Code marketplace submission is your action after run 3; I check its requirements then
**Cut by ponytail:** spec text pasted into the builder prompt (the Read rides in the builder's first message with its ToolSearch: no main-context growth); a frame-plan test (removing orbit fixes the loop); a separate "≥ 3 calls per message" assembly rule (one batching rule covers both builders); the package listing (the isolated install proves it); the push question (stays at run 3); the GIF frame-diff checks (your look is the gate).
**Go:** clears runs 1–2 and run 1's merge into main. Run 3 is yours, after run 2 passes and a push you clear.

ctx 48%
---
