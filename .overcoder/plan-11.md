Status: proposed 2026-12-18 · to be audited by the successor overseer before it is shown for a go

---
## Plan 11 · Cut the skill to what earns its keep, then prove the saving before any full run
**You'll be able to:** know, from measurements and before spending a full run, whether the skill makes the radial prompt cheaper than stock (29.1 M tokens); and get the clean 0.6.4-style GIF back.
**Runs:** 2 worker runs, then your checkpointed run · **Needs from you:** a go

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | cut-skill (0.8.0, no CAD) | sonnet/medium | ~30 | on go |
| 2 | ab-measure (CAD) | sonnet/medium | ~30 | after 1 is merged; SolidWorks free |
| 3 | checkpointed run (you) | Opus main | — | only if run 2 passes its gate |

### Where run 3 (0.7.0) spent 64.8 M tokens (measured, session 02adfd62)
- **Main 24.1 M** (89 msgs, context 98 K → 349 K). Two causes:
  - A shadow 3D model: the rules "sweep against every neighbour before the first reply", "rerun sweeps on the written specs", "volume in every EXPECT" and "explode clears its neighbours" made Opus model the whole engine in Python (manifold3d: volumes, 3D clashes, an explode sim). That work raised context by ~170 K, cost most of the 175 K output tokens, and caused the re-approval after "Send".
  - Orchestration: ~43 messages at ~300 K for 13 builders (async launch, notice, comment, plan updates).
- **Parts 26.9 M** (287 msgs, 393 calls; only ~160 are modelling). Three failed attempts cost 9.0 M; the cause each time was faces that only touch. About 170 calls were overhead: Read 27, ToolSearch 16, new/close/save/material 62, get_status 12, list_* 29.
- **Assembly 13.8 M** (99 msgs, 196 calls at ~2 a message, context up to 246 K); a follow-up for rounded PLACED positions.
- **Worked:** `select:` tool lists (builder context 74 K, was 105 K); the render took ~13 min.
- **The GIF got worse,** with three causes, all my 0.7.0 additions: `cutaway` hides parts in one frame (frame 36); `orbit` changes the zoom at the start of the explode (frames 72–75, diffs up to 27× the median); the last frame doesn't match the first.

### Ponytail audit: verdicts (only what earns its keep stays)
| Item | Verdict | Why |
|---|---|---|
| Design reply, modes, checklists, defaults, conventions, spec format, lint, EXPECT bbox + counts | keep | the skill's value; cheap |
| `select:` tool lists, PLACED static parts, one-line PASS, tiny parts share a builder | keep | measured to work |
| Resumable frames, one render per pose, explode only changed steps | keep | 3× faster, no lost renders |
| `geometry.py` plate / revolve / profile | keep | exact volumes without hand math |
| Pre-reply sweep against every neighbour; "rerun sweeps on the written specs"; explode-clearance requirement | **delete** → before the reply, check only the mechanism itself (stroke, rod angle, moving part in its bore) in a short script. Full clearance is the CAD's `check_interference` at the 4 DRIVER angles (already in EXPECT) | they built the shadow model and the re-approval |
| EXPECT volume "by hand otherwise" | **delete** → volume only where `geometry.py` computes it; elsewhere the builder reports the CAD volume, ungated | needs a second model of each part |
| "Numeric work in a script file" (0.7.0) | **delete** | invited the shadow model |
| "Propose 3–5 visible details the user didn't name, on by default" | **delete** → offer them, off by default | adds features to every display run; stock showed realism without the rule |
| `cutaway`, `orbit`, `--preview` | **delete** (code, docs, lint, tests) | made the GIF worse; the preview caught nothing |
| Plugin ships the whole repo (showcase, docs, .overcoder, trials) | **delete** → ship only the skill | the run listed showcase/ and docs/: tokens, and a path to copying the earlier radial design |
| Separate pins at display/explode (0.6.2, your rule) | **delete** (user); the prompt asks for them | 2 parts, 9 instances and 18 of the 44 mates in run 3 |
| Plugin builder agent, Sonnet main, Haiku builders, sub-assemblies, linkage.py, rasterizer | stay cut | unmeasured or radial-specific |

### Changes that cut calls (new, general to any assembly)
- **Faces never only touch:** features that meet overlap or clear by ≥ 0.2 mm: no tangent cuts, no line or point contact. Run 3: 3 retries, 9.0 M.
- **Builder handoff:**
  - the spec text goes in the prompt, so the builder doesn't Read it;
  - no `get_status` (the main checks once);
  - `list_*` only after a failure;
  - independent calls batched in one message; material, save and close in one;
  - builders are named `model: sonnet` (price only).
- **Main orchestration:** builders run in the foreground, one call each, with no text or plan update between them.
- **Assembly:** at least 3 independent calls per message (inserts, transforms, mates of different instances); PLACED coordinates written exactly, to 6 decimals.

#### 1 · cut-skill
**Builds:** every *delete* and *change* above in `SKILL.md`, `build-spec.md`, `lint_spec.py`, `make_gif.py` and the tests. The plugin package contains only the skill (check by listing the installed cache after `claude plugin update`). Version 0.8.0.
**Done when:**
- pytest, lint on `showcase/radial/build/*.txt` and `plugin validate --strict` pass;
- SKILL.md is shorter than 317 lines;
- `grep` finds no cutaway, orbit or preview in the skill folder;
- the installed cache lists only `.claude-plugin`, `skills`, `LICENSE` and `README.md`.

#### 2 · ab-measure: the gate that makes the saving measured, not estimated
**CHECK FIRST:** the 0.8.0 plugin is installed and enabled.
**Builds:** nothing. It measures:
- **(a) Builders, A/B:** rebuild three run-3 parts from their own specs in `radial test 0.7\` (front-case, master-rod, head), exactly as the 0.8.0 Handoff says (a Sonnet builder subagent each). Tokens and messages per part go next to run 3's: front-case 2.54 M / 27, master-rod 2.29 M / 25, head 2.79 M / 29 on its passing try.
- **(b) Assembly:** rebuild `radial5-engine-v1.assembly.txt` the 0.8.0 way, and record its tokens, messages and calls (run 3: 13.8 M / 99 / 196).
- **(c) GIF:** render it with the cleaned renderer.

**Done when:** a table of the three parts and the assembly, old vs new, is written in `.overcoder/ab-measure.md`, and the GIF has no frame-to-frame jump above the explode's own largest step and a last frame equal to the first.
**Gate:** project run 3 with the measured new unit costs: main ≤ 7 M (to be confirmed at the checkpoint) + parts (run 3's successful parts × the measured new/old ratio) + assembly (measured). Pass only if the projection is ≤ 23 M (80 % of stock). Fail → stop and report: no run 3, and the next cut comes from the table.

#### 3 · checkpointed run (you, only if run 2 passes)
The same prompt, plugin 0.8.0, a new empty folder, **SolidWorks closed.** The skill writes the specs, then stops to ask for SolidWorks; that is the checkpoint. I measure the main's tokens and the spec's feature count and re-project. Under 23 M → you start SolidWorks and say go; the run continues, and nothing is wasted. Over → stop there.

**Q1 answered (user, 2026-12-18):** drop the separate-pins rule from the skill; the radial test prompt asks for the pins as separate parts instead (so run 3's projection keeps the pin builder, instances and mates: no ~4 M credit). The stock baseline had no such line in its prompt and built integral pins; this makes the skill run do more, not less.

**Defaults:** builders on Sonnet (price, measured in 0.6.3) · time compared, not gated · no change justified by the radial example alone

**Ponytail:** cut sub-assemblies for repeated parts (explode inside them unverified), the plugin builder agent, the Sonnet main, a lint for touching faces (a rule is enough), a new frame-diff tool (a one-off check in run 2), and the time gate.

**Go:** clears runs 1–2 and the merge of run 1 into main. No push without your yes. Run 3 is yours and only after run 2 passes.
---
