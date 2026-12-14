Status: approved 2026-12-14 · rev 3 (packaging goes inside the gif-fix run)

---
## Plan 7 · Sharp GIF and the showcase write-up
**You'll be able to:** link a finished showcase: `showcase/radial/` holds the prompt, the session's replies, specs, SolidWorks files, a sharp GIF and METHOD.md (what the session did, tokens, minutes, files, deviations, interventions). The README's Showcase section opens with the GIF and a short brief.
**Runs:** 1 session · **Needs from you:** a go; SolidWorks open and no other CAD run during the render

The showcase build is done and is not rerun: every part and the assembly pass their EXPECT.

**Ruling: inside, not alongside.** The README brief embeds the new GIF, so packaging has to follow the re-render anyway. One session means one brief, one merge, and no handoff of the GIF path. Running alongside would only save the ~20 min of stats work, and it would need a second session plus a merge ordered around the GIF.

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | gif-fix + package | sonnet/high, fresh worktree | ~50 | on go |

#### 1 · gif-fix + package
**A. Renderer** (`skills/vibe-modelling-skill/scripts/make_gif.py`)
- Bind SolidWorks by dynamic dispatch, so a gen_py cache can't break it.
- Capture each frame at ≥ 2× the output size and downsample, which anti-aliases. First find what SolidWorks 2020 really renders above screen size: image export with print capture at a set DPI, a larger graphics area, or the anti-aliasing option. Measure it, and fix the `grab` docstring to match. If nothing works, use the largest graphics area the screen allows and say so.

**B. Rule** (SKILL.md): run sweep and clearance checks on the shapes in the written specs, and rerun them if a spec's shape differs from the one checked in the first reply. Write it as a rule, with no incident story. Plugin 0.6.4.

**C. Re-render** `Showcase Test\radial5-engine-v2.assembly.txt` without changing the spec. Keep the old GIF as `radial5-engine-v2-lowres.gif`.

**D. Statistics.** These come from the showcase session's transcript at `~/.claude/projects/D--Documentos-Proyectos-Proyectos-SolidWorks-vibe-modelling-skill/b9a30289-dadc-4dda-a81d-a0c23af4c8fa.jsonl`, plus its 46 subagent transcripts in the folder of the same name.
- **Tokens:** input, output and cache, for the main session and for each subagent, with a total.
- **Minutes:** wall-clock per phase (first reply, specs, parts, assembly, delta, render) and active versus idle time.
- **Tool calls and counts:** tool calls per phase, plus the number of parts, features, mates and files.
- **Deviations and interventions:** the link-rod delta and the renderer retries are deviations. An intervention is anything the user typed after "send" other than approvals.

The numbers come from a script run over the JSONL files, never estimated.

**E. Package**
- **Move the outputs:** `Showcase Test\` goes to `showcase/radial/build/`: specs, deltas, SLDPRT/SLDASM and both GIFs. Skip the `~$` lock files, then delete `Showcase Test\`.
- **Save the send reply:** quote it verbatim from the transcript into `showcase/radial/final/showcase-send-reply.md`.
- **Write `showcase/radial/METHOD.md`:**
  - the prompt;
  - what happened, step by step;
  - the D tables;
  - the files list;
  - what worked;
  - what to change next time. Keep it honest: the run succeeded with one rebuild and renderer retries.
- **Update PROMPT.md** to the final wording, ending "…spark plugs and bolt heads.". Fillets, chamfers and pins move to "left to the skill"; cite d-reply and the showcase first reply as the evidence.
- **README Showcase section:** the new GIF on top, then a 3–4 line brief: the prompt, "send", and the headline numbers (parts, mates, minutes, tokens). Link METHOD.md.

**Done when:**
- a 3× crop of frame 0 is visibly sharper than the low-res GIF;
- the GIF is ≤ 8 MB;
- METHOD.md's numbers trace to the script's output;
- all links resolve;
- pytest, lint and `plugin validate --strict` pass.

**After:** I look at the GIF and README, merge, fetch + merge, then push.

**Cut by ponytail:**
- a showcase rebuild;
- a second session for packaging;
- the master-rod explode change and the ground-outline rule (not defects);
- a fresh first-reply check;
- looking into the RPC drop;
- changes to the GIF size or palette.

**Go:** clears the run, its merge, and the push once I've seen the GIF.

ctx ~49%
---
