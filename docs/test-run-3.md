# Test run 3 — SKILL.md v0.5

Date: 2026-12-08. One fresh Sonnet agent. It read a copy of `SKILL.md` (its one permitted file read; the text was not pasted into its prompt), was told it had no tools after that, and got one prompt, then "send". No hints, no correction. The user's global agent instructions were also in its context. No CAD build.

Prompt: "model a simple single-cylinder engine I can animate: the crank turns and the piston moves. Keep it to the main parts."

Output: turn 1 ending with "Send now or change anything?", then 5 part specs and 1 assembly spec.

| Check | Result |
|---|---|
| `lint_spec.py` errors | Pass: 0 errors in 6 specs; 4 warnings, all false (finding 1) |
| One name and value per shared parameter | Pass: `cyl_bore_d`, `main_d`, `crankpin_d`, `wristpin_d`, `crank_r`, `rod_t` identical wherever used |
| Volume and absolute bbox in every part EXPECT | Pass: 5 of 5; volumes agree with a separate hand calculation |
| Assembly spec matches the template | Pass: the seven lines in order, 5 instances, 11 mates with DRIVER, 0° and sense stated, one direction per explode step, piston origin at 0/90/180/270° |
| Axis mapping inside each spec | Pass |
| Values unchanged after "send" | Pass |
| Wrist pin revolved | Pass |

SKILL.md was not revised and the agent was not rerun.

## New findings

Not fixed in this run.

1. **Lint reports used parameters as unused** when they follow a range (`x 0..piston_d/2`): the check treats the second dot as a member access. → `lint_spec.py`.
2. **Not verified:** whether the 11 mates over-define the assembly, and whether the geometry is free of interference. Both need a CAD build.
