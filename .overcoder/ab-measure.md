# ab-measure: 0.8.0 builder handoff vs run 3 (0.7.0)

**Gate: PASS** (projected 16.0 M ≤ 23 M). One of the three parts FAILed first try, so the projection does not include retries.

Tokens = input + cache write + cache read + output, each assistant `message.id` once. Same counter for old and new. Recomputed run-3 values match the brief.

| Item | Old tokens | msgs | calls | New tokens | msgs | calls | New/old | Result |
|---|---|---|---|---|---|---|---|---|
| front-case | 2.54 M | 27 | 29 | 0.53 M | 6 | 11 | 0.21 (stopped early) | **FAIL** |
| master-rod | 2.29 M | 25 | 31 | 0.53 M | 6 | 26 | 0.23 | PASS |
| head | 2.79 M | 29 | 32 | 1.30 M | 13 | 30 | 0.47 | PASS |
| assembly | 13.80 M | 99 | 196 | 2.51 M | 15 | 242 | 0.18 | PASS |

## Projection

P = 7 M (main, estimate) + 17.96 M (run-3 part builders 26.98 M − failed tries 9.00 M) × parts ratio + new assembly 2.51 M

| Parts ratio | Value | P |
|---|---|---|
| PASS parts only (master-rod, head) | 0.361 | **15.99 M** |
| All three (biased low: front-case stopped early) | 0.310 | 15.08 M |

The 7 M main-session figure is not measured by this run.

## front-case FAIL (not retried)

- Stopped at feature 4 of 13 (first circular pattern, `Pad flat`); part not saved.
- Builder's reason: `add_circular_pattern` cannot pattern about Y ("No cylindrical face found at (0.0, 0.0)").
- Run 3's builder got the same error, then passed `center_x_mm: 0, center_y_mm: 36` and made all the patterns (`Pad flat`, `Pad bore`, `Tube boss`, `Bolt head`).
- The head builder hit the same error and solved it itself (`center_y_mm: 5.5`).

## Deviations seen

- All builders ran in the background. The rule says foreground, but the Agent tool in this session has no `run_in_background` option, so it was not a choice of the main session. Token counts are unaffected.
- head: used `list_edges`, not on the part-builder tool list. Volume +1.9 mm³ (0.008 %) over EXPECT; the builder passed it (spec gives no tolerance).
- master-rod: volume +1.0 mm³ (0.008 %) over EXPECT; passed the same way.
- assembly: "top plane coincident" mates built as distance mates; DRIVER is `D1@Ángulo1` with a 54.039° offset from the spec's angle.
- The assembly builder left the SLDASM open, so the first `make_gif.py` run stopped after 5 s ("close radial5-engine-v1.SLDASM first"). Closed it and re-ran.

## GIF

`D:\Documentos\Proyectos\Proyectos SolidWorks\ab-measure 0.8\radial5-engine-v1.gif` (800 × 800, 180 frames, 2.40 MB). Render: 14.6 min (873 s).

Spot check of 8 frames: the engine is closed during the turn (cutaway removed from RENDER), so only the prop hub visibly moves; the explode shows the internals.

## Cost of this run

| Who | Tokens |
|---|---|
| Builders (4) | 4.87 M |
| This session, up to writing this file | 4.00 M |
| Total | 8.87 M |
