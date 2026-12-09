# Subagent pilot: one part = one Sonnet subagent

Run 2 of plan 5. Each part was built by a fresh Sonnet subagent (general-purpose) via the `solidworks-hjbaard` MCP, one after the other. The main session modelled nothing. Files: `docs/subagent-pilot/piston-pilot.SLDPRT`, `docs/subagent-pilot/wrist-pin-pilot.SLDPRT`.

## Handoff text used (paths shortened here; the real ones were absolute)
```
Spec file: <repo>\docs\test-run-3\specs\<part>-v1.txt
Build it with the solidworks-hjbaard MCP (load its tools via ToolSearch) following the spec's feature order; check volume/bbox after each step; then verify every EXPECT line and report each as pass/fail with the measured value; save as <repo>\docs\subagent-pilot\<part>-pilot.SLDPRT; report deviations from the spec. Don't touch other open documents; close your part when done.
```

## Result: the handoff works; spec and tool gaps, not the handoff, caused both misses

### piston (87,111 tokens, 17 tool calls, ~101 s)
| EXPECT | Result |
|---|---|
| bbox 39.9 × 36 × 39.9, X/Y/Z ranges | PASS, exact |
| volume 35409.5 | PASS, 35409.84 (+0.34, 0.001%) |
| 1 body | PASS |
| 1 hole through both sides | PASS (two r=5 faces at z=±12.475) |
| 3 features | **FAIL**: 4 (Body, RodSlot, PinHole, PinHole2) plus helper plane SlotPlane |

Deviations: pin hole is two cuts (tools cut one direction per call, no through-all-both); plain Ø10, no H7; slot via helper plane at y=-3 with symmetric depth 26 (no start-offset option); material not set.

### wrist-pin (tokens/time not shown in the notification)
| EXPECT | Result |
|---|---|
| bbox 10 × 10 × 34 (Z −17..17) | **FAIL**: measured 10 × 34 × 10, axis along Y |
| 0 holes | PASS |
| 1 feature | PASS |
| 1 body | PASS (inferred from 3 faces; `list_bodies` not called) |
| volume 2670.4 | PASS, 2670.35 |

Cause: the MCP revolves only about Y on the Front plane. The subagent did not substitute an extrude on a rotated plane, because the MCP guide says to stop on a missing operation, and reported instead. Fix options: build the pin in its Y-axis orientation and rotate it at assembly (set_component_transform), or spec an extrude on a rotated plane.

## Findings
- A subagent given only a spec path plus the short handoff built both parts, measured, and reported honestly pass/fail per EXPECT line with values. It also flagged every deviation and did not improvise past a missing tool.
- Both failures are spec-vs-MCP mismatches the spec writer can avoid: feature counts that assume a through-both hole or start offsets, and axes other than Y on revolves.
- Minor: the subagent did not set material (spec has none to set mechanically) and the file name follows the handoff, not the spec's `file` field.

## Proposed SKILL.md handoff rule (wording only; not applied)
> Build each part in its own subagent: hand it only the spec path, the instruction to follow the feature order and check volume/bbox after each step, to report every EXPECT line as pass/fail with the measured value, to save to a named path, and to report deviations and stop (not improvise) when the MCP lacks an operation; write specs in MCP-native form (revolves about Y, hole through-all counted as the tools cut it).
