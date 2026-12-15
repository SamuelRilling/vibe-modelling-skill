Status: superseded 2026-12-15 by plan-9 (runs folded in)

---
## Plan 8 · Open items from investigation-v05 and VERDICT
**You'll be able to:** trust lint on the constructs the builder can't make, hand the skill to a user with no folder in mind, and render a showcase GIF in about half the time.
**Runs:** 2 sessions · **Needs from you:** a go; for run 2, SolidWorks free (after the comparison build)

Most items are already closed by 0.6.x or have no evidence from the showcase run. What is left:

| # | Run | Model | Turns | CAD | Starts |
|---|---|---|---|---|---|
| 1 | skill-tune | sonnet/medium, fresh worktree | ~25 | no | on go (can run during the comparison build) |
| 2 | render-speed | sonnet/high, fresh worktree | ~40 | yes | after the comparison build |

#### 1 · skill-tune (0.6.5)
- **Lint** (`lint_spec.py`): `mid-plane` and `both directions` become errors. Today lint lists mid-plane as a valid end condition, against SKILL.md and build-spec.md. Re-run the range-regex false warning on `docs/test-run-3/specs` and fix it if it still fires. Add a test for each.
- **SKILL rules**, from the builder limits the showcase hit (as rules, no incident story):
  - A circular pattern spaces its copies evenly over 360°. Uneven or partial sets are separate features.
  - Corners that a pattern copies are exact: parameter expressions, never rounded decimals.
  - Files go in the working folder unless the user names another. This was the VERDICT's open item.
- **METHOD.md line 9**: it says "in an empty folder". The session ran in the repo checkout with outputs in a subfolder. It read the repo's project-memory note and listed `examples/`, and nothing else from the repo. Say that.
- Done when pytest, lint on all build and test-run-3 specs, and `plugin validate --strict` pass.

#### 2 · render-speed (`make_gif.py`)
- First time the per-frame steps over 5 frames of `showcase/radial/build/radial5-engine-v2.assembly.txt`: rebuild, explode toggle, TIFF capture.
- Render each distinct pose once. A turn past 360° repeats poses, so reuse those frames. That saves 36 of 161 renders.
- Then cut the largest measured cost that leaves the image unchanged, for example the rebuild between explode frames if `check_explode` still passes.
- Done when the radial v2 re-render takes ≤ 25 min (from 45) and its frames match the current GIF by eye. Plugin 0.6.6. Then push.

**Cut by ponytail:**
- **Builder profile doc (#1).** The rules in 0.6 already keep the specs buildable: the showcase's 12 specs built with only tool-limit deviations.
- **Feature-count gating (#2).** SKILL now defines a feature as a numbered line, and every showcase EXPECT passed.
- **Spec-set check (#4).** The showcase had no cross-file error.
- **`geometry.py solid` (#5).** The one wrong volume was caught by the EXPECT gate.
- **Builder contract (#6).** 15 subagent reports were usable without it.
- **Already done:**
  - build-spec drift (#7), fixed in 0.6.3;
  - the spec-driven GIF (#8);
  - VERDICT's "renderer missing", "explode shallow" and "lint new forms".
- **Ceiling expansion (#9).** No request needs lofts or sweeps yet.
- **VERDICT nose-up attitude and head feature counts.** Harmless; you called the showcase a success.
- **The RPC crashes.** No cause is known yet. If run 2 still crashes, a resume-from-frame flag is the fix.

**Go:** clears both runs, their merges, and the pushes.

ctx ~38%
---
