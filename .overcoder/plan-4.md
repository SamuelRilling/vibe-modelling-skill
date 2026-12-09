Status: approved 2026-12-09

---
## Plan 4 · Build v0.5's engine specs in CAD
**You'll be able to:** open the specs SKILL.md v0.5 wrote in test run 3 as SolidWorks parts and a mated assembly, and read in `docs/test-run-3.md` whether they build as written: every EXPECT, whether the 11 mates over-define, any interference.
**Runs:** 2, sequential (one SolidWorks) · **Needs from you:** a go; keep SolidWorks open until run 2 ends

| # | Run | Model | Turns | Starts |
|---|---|---|---|---|
| 1 | v05-parts | sonnet/medium | ~100 | on go |
| 2 | v05-assembly | sonnet/medium | ~40 | after 1 merges |

#### 1 · v05-parts
**Builds:** the 6 specs copied word for word from test run 3's transcript into `docs/test-run-3/specs/` (they were never committed), then the 5 parts in SolidWorks, saved to `docs/test-run-3/`, one commit per part. Builders never edit specs: workarounds for MCP limits are logged, spec errors are findings. · **Done when:** each part's bbox, volume and counts match its EXPECT or the mismatch is a finding, in a results table in `docs/test-run-3.md`. · **Why ~100 turns:** the last parts run took about 20 turns per part through this MCP.

#### 2 · v05-assembly
**Builds:** the assembly from the assembly spec, in `docs/test-run-3/`. · **Done when:** the assembly EXPECT is checked (components, 11 mates, no over-definition, no interference at 0/90/180/270°, piston heights) and the results are in `docs/test-run-3.md`; finding 2 is closed or turned into concrete findings.

**Defaults:** specs and CAD files live in `docs/test-run-3/` (the showcase keeps its own engine) · no GIF · SKILL.md changes wait for the findings, in a later plan · usage: Pro, weekly 62 % used; the last parts + assembly pair cost about 20 points of a 5-hour window
**Cut by ponytail:** lint of the recovered specs (test run 3 already linted them: 0 errors); separate hand volume check (done in test run 3); full test suite (no code changes)
**Go:** clears runs 1 and 2 and their merges into main (no push).

ctx 33%
---
