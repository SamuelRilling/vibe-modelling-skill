# LOG
2026-11-01 · v0.1 skill + research · opus (inline) · SKILL.md, prompt-research.md · 7d545e9
2026-11-01 · test run 1 · sonnet subagents · 5 gate tests pass; 5 fixes found · 2d689a0
2026-11-01 · v0.2 fixes · opus (inline) · fixes applied · 9718e0f
2026-11-01 · SolidWorks builds · opus (inline, sw_mcp) · bushing + plate match EXPECT volumes · 8ad1e6f
2026-11-02 · conventions + README · opus (inline) · orientation/origin/iteration rules · e696c07, 0c4adfe
2026-11-02 · v0.3 portable skill · opus (inline) · build-spec doc, examples, geometry.py, lint_spec.py, plugin, public repo · 74ce9d6..2457993
2026-11-02 · README install guide · opus (inline) · d8e6f4d
2026-12-08 · executor switch · opus (inline) · hjbaard solidworks-mcp installed, selftest 15/15, sw_mcp removed · no repo change
2026-12-08 · skill-assemblies · sonnet/medium · assembly spec format, checklist, lint, pivot example, v0.4.0 · f37b43d
## Tips
- PowerShell 7 has no Marshal.GetActiveObject; check SolidWorks COM from Python (win32com) or the MCP's selftest
- `claude mcp add` with -e: run from bash and put the name first; PowerShell mangles `--`
- SolidWorks volumes are the reliable EXPECT check; scripts/geometry.py reproduces them to 0.1 mm³
