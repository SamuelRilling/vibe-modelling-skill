Status: approved 2026-12-08 · rev 1

---
## Plan 1 · Assemblies groundwork
**You'll be able to:** describe an assembly (parts, mates, what moves, explode order) and get a checked build spec for it, and know whether SolidWorks 2020 can animate an exploded view through the API, before planning the engine.
**Runs:** 2 · **Needs from you:** Q1 and a go ✎

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | explode-spike | sonnet/medium | ~25 | on go |
| 2 | skill-assemblies | sonnet/medium | ~30 | on go, parallel with 1 |

#### 1 · explode-spike
**Builds:** `showcase/explode_spike.py` (Python, win32com, stdlib + Pillow), driving the running SolidWorks: a 2-part assembly (block + pin, concentric + coincident), an exploded view with ≥1 step, screenshots collapsed and exploded, and a test of editing a step's distance (for an animated explode) and of stepping an angle mate (for motion frames). Uses solidworks-hjbaard tools where they cover it. **Done when:** the script runs end to end on SolidWorks 2020 and the report answers yes/no for "explode created", "step distance editable", "angle mate steppable", with the PNGs committed under `showcase/spike/`. **CHECK FIRST:** SolidWorks is running and `uvx solidworks-mcp --selftest` still passes.
**Q1** ✎ Where do the showcase/engine CAD files live? *I'd pick `showcase/` in this repo: worktrees and git cover them; SLDPRT files are a few MB.* Otherwise the parent folder, outside git, and the spike's PNGs go there too.

#### 2 · skill-assemblies
**Builds:** assembly section in `docs/build-spec.md` (ASSEMBLY with ground part, COMPONENTS referencing part specs + bought parts, MATES by role, FREE line, DRIVER angle mate, EXPLODE steps, EXPECT: component count, mate count, no interference at 0/90/180/270°); `skills/vibe-modelling-skill/SKILL.md`: assembly checklist (what moves, ground part, fits between mating parameters, explode order), two Conventions lines (assembly origin = ground part origin; mates reference named features), Ceiling updated (assemblies in, drawings out); one small 2-part example under `examples/`. **Done when:** the new example passes `lint_spec.py` unchanged or with assembly headers accepted, and `python -m unittest discover -s tests` passes.

**Defaults:** assembly spec = separate part specs linked by shared parameters (conventions rule 3), not a merged mega-spec → doing this unless you say otherwise. Explode fallback if the spike says no: one static exploded screenshot plus a camera orbit.
**Cut by ponytail:** own MCP (ten exist; hjbaard measures every call) · slider-crank script, DOF counting, interference-over-range check (one-line formula; hjbaard `check_motion` covers it) · separate INTERFACES section (conventions rule 3) · MOTION/visual block in the spec (GIF script arguments, not design data) · standalone engine example (the engine plan produces it) · assembly rules in lint_spec.py (add when the first assembly spec exists)
**Note** ✎ Your 5-hour limit is at 88% (resets 14:50 UTC); two parallel runs may hit it mid-run. Say "go after reset" to wait.
**Go:** clears runs 1, 2 and their merges into main. No push.

ctx 27%
---
