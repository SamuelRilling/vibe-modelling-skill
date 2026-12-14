Status: draft 2026-12-14 · rev 2 (one batched run; master rod is correct)

---
## Plan 7 · Sharp GIF
**You'll be able to:** get a showcase GIF that stays sharp when zoomed in, re-rendered from the files already built. Any assembly spec renders with or without a gen_py cache.
**Runs:** 1 session · **Needs from you:** a go; SolidWorks open and no other CAD run meanwhile

The showcase run counts as done: all parts and the assembly pass EXPECT, and the exploded view is correct. The master rod leaves down the crank axis by design.

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | gif-fix | sonnet/high | ~30 | on go |

#### 1 · gif-fix
- **COM binding** (`make_gif.py`): bind SolidWorks by dynamic dispatch, so a gen_py cache can't break it.
- **Sharpness** (`make_gif.py`): capture each frame at ≥ 2× the output size and downsample, which anti-aliases. First find what SolidWorks 2020 really renders above screen size: image export with print capture at a set DPI, a larger graphics area, or the anti-aliasing option. Measure the result, and fix the `grab` docstring to match. If nothing works, use the largest graphics area the screen allows and say so.
- **Checks rule** (SKILL.md): run sweep and clearance checks on the shapes in the written specs, and rerun them if a spec's shape differs from the one checked in the first reply. Write it as a rule, with no incident story. Plugin 0.6.4.
- **Re-render** `Showcase Test\radial5-engine-v2.assembly.txt` without changing the spec. Keep the old GIF as `radial5-engine-v2-lowres.gif` for comparison.

**Done when:**
- a 3× crop of frame 0 is visibly sharper than the low-res one;
- the GIF is ≤ 8 MB;
- pytest, lint and `plugin validate --strict` pass.

**After:** packaging (plan-6 run 3) with the new GIF, then the push once I've seen it.
**Cut by ponytail:**
- the master-rod explode delta (not a defect);
- the ground-outline explode rule;
- a second run or session;
- a showcase rebuild;
- a fresh first-reply check;
- looking into the RPC drop, which a restart fixed;
- changes to the GIF size or palette.

**Go:** clears the run, its merge, packaging, and the push once I've seen the GIF.

ctx ~47%
---
