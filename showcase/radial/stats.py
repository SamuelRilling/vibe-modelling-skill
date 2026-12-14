"""Statistics of the radial-engine showcase run, read from the session transcripts: python stats.py > stats.md

Every number comes from the JSONL transcripts of the session and its subagents (tokens, timestamps,
tool calls, typed messages) or from the spec files in build/ (counts). Nothing is estimated.
Transcript timestamps are UTC.
"""
import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HOME = Path.home() / ".claude" / "projects" / "D--Documentos-Proyectos-Proyectos-SolidWorks-vibe-modelling-skill"
SESSION = HOME / "b9a30289-dadc-4dda-a81d-a0c23af4c8fa.jsonl"
IDLE_GAP = timedelta(minutes=5)  # no transcript event for this long = idle
TOKEN_FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
PHASES = ("first reply", "specs", "parts", "assembly", "link-rod delta", "render")
NOTIFICATION = re.compile(r"^<(task-notification|agent-message)")


def when(record):
    return datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00"))


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def text_of(content):
    if isinstance(content, str):
        return content
    return " ".join(b.get("text", "") if isinstance(b, dict) and b.get("type") == "text" else
                    text_of(b.get("content", "")) if isinstance(b, dict) and b.get("type") == "tool_result" else ""
                    for b in content)


def tool_uses(records):
    """Unique tool_use blocks as (timestamp, block): a streamed message repeats its blocks.
    SubagentHandback, the subagent's way of delivering its report, is not counted as work."""
    seen, result = set(), []
    for r in records:
        if r.get("type") == "assistant":
            for b in r["message"]["content"]:
                if b.get("type") == "tool_use" and b["id"] not in seen and b["name"] != "SubagentHandback":
                    seen.add(b["id"])
                    result.append((when(r), b))
    return result


def tokens(records, until=None):
    """Usage summed per API message (a streamed message is logged several times: take its largest)."""
    by_message, requests = {}, set()
    for r in records:
        if r.get("type") != "assistant" or (until and when(r) > until):
            continue
        usage, key = r["message"].get("usage") or {}, r["message"].get("id")
        row = by_message.setdefault(key, dict.fromkeys(TOKEN_FIELDS, 0))
        for field in TOKEN_FIELDS:
            row[field] = max(row[field], usage.get(field) or 0)
    total = dict.fromkeys(TOKEN_FIELDS, 0)
    for row in by_message.values():
        for field in TOKEN_FIELDS:
            total[field] += row[field]
    return total, len(by_message)


def typed_messages(records):
    """(timestamp, text) of what the user typed: queued prompts that are not task or agent notifications."""
    return [(when(r), r["content"]) for r in records
            if r.get("type") == "queue-operation" and r.get("operation") == "enqueue"
            and not NOTIFICATION.match(r["content"].lstrip())]


def hhmm(t):
    return t.strftime("%H:%M")


def minutes(delta):
    return delta.total_seconds() / 60


def number(n):
    return f"{n:,}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return out


def load_subagents(folder):
    agents = []
    for path in sorted(folder.glob("agent-*.jsonl")):
        meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
        records = read(path)
        stamps = [when(r) for r in records if r.get("type") in ("assistant", "user")]
        models = Counter(r["message"].get("model") for r in records if r.get("type") == "assistant")
        agents.append({"id": path.stem[len("agent-"):], "meta": meta, "records": records, "start": min(stamps),
                       "end": max(stamps), "model": models.most_common(1)[0][0] if models else "?"})
    return sorted(agents, key=lambda a: a["start"])


def token_section(main, main_tokens, agents, end):
    rows, total = [], dict(main_tokens[0])
    rows.append(["main session", "—", number(main_tokens[1]), *(number(main_tokens[0][f]) for f in TOKEN_FIELDS),
                 number(sum(main_tokens[0].values()))])
    sub_total, sub_n = dict.fromkeys(TOKEN_FIELDS, 0), 0
    for a in agents:
        t, n = tokens(a["records"])
        total = {f: total[f] + t[f] for f in TOKEN_FIELDS}
        sub_total = {f: sub_total[f] + t[f] for f in TOKEN_FIELDS}
        sub_n += n
        rows.append([f"{a['id'][:8]} {a['meta']['description']}", a["model"], number(n),
                     *(number(t[f]) for f in TOKEN_FIELDS), number(sum(t.values()))])
    rows.append([f"subtotal: {len(agents)} subagents", "", number(sub_n),
                 *(number(sub_total[f]) for f in TOKEN_FIELDS), number(sum(sub_total.values()))])
    rows.append(["**total**", "", number(main_tokens[1] + sum(tokens(a["records"])[1] for a in agents)),
                 *(f"**{number(total[f])}**" for f in TOKEN_FIELDS), f"**{number(sum(total.values()))}**"])
    lines = ["## Tokens", "",
             f"Main session counted up to the GIF delivery ({hhmm(end)} UTC); each API message once. Subagents: all of their messages.", ""]
    lines += table(["run", "model", "API messages", "input", "output", "cache read", "cache write", "all four"], rows)
    roles = (("main session", None), ("part builds", r"part"), ("assembly build", r"assembly(?!.*delta)"), ("link-rod v2 delta", r"delta"))
    role_rows = []
    for label, pattern in roles:
        if pattern is None:
            t, n = main_tokens[0], main_tokens[1]
        else:
            group = [a for a in agents if re.search(pattern, a["meta"]["description"], re.I)]
            per_agent = [tokens(a["records"]) for a in group]
            t = {f: sum(x[0][f] for x in per_agent) for f in TOKEN_FIELDS}
            n = sum(x[1] for x in per_agent)
        role_rows.append([label if pattern is None else f"{label} ({len(group)} subagent{'s' * (len(group) != 1)})", number(n), *(number(t[f]) for f in TOKEN_FIELDS), number(sum(t.values()))])
    role_rows.append(["**total**", number(sum(int(r[1].replace(",", "")) for r in role_rows)),
                      *(f"**{number(total[f])}**" for f in TOKEN_FIELDS), f"**{number(sum(total.values()))}**"])
    lines += ["", "By role:", "", *table(["role", "API messages", "input", "output", "cache read", "cache write", "all four"], role_rows), ""]
    parts = [a for a in agents if "part" in a["meta"]["description"].lower()]
    part_total = sum(sum(tokens(a["records"])[0].values()) for a in parts)
    lines += ["", f"Subagents: {len(agents)} transcripts ({len(parts)} part builds, "
              f"{part_total:,} tokens over all four counters). Cache read is {total['cache_read_input_tokens'] / sum(total.values()):.0%} "
              f"of the total; input + output + cache write is {number(sum(total[f] for f in TOKEN_FIELDS if f != 'cache_read_input_tokens'))}."]
    return lines, total


def find_markers(main, agents):
    calls = tool_uses(main)
    typed = typed_messages(main)
    starts = {a["meta"]["description"]: a for a in agents}
    assembly = next(a for a in agents if re.search(r"assembly", a["meta"]["description"], re.I)
                    and not re.search(r"delta", a["meta"]["description"], re.I))
    deltas = [a for a in agents if re.search(r"delta", a["meta"]["description"], re.I)]
    gif_runs = [(t, b) for t, b in calls if b["name"] == "Bash" and re.search(r"uv run .*make_gif\.py", b["input"].get("command", ""))]
    delivered = next(t for t, b in calls if b["name"] == "SendUserFile")
    first_agent = next(t for t, b in calls if b["name"] == "Agent")
    return {"t0": typed[0][0], "send": typed[1][0], "parts": first_agent, "assembly": assembly["start"],
            "delta": assembly["end"], "render": gif_runs[0][0], "end": delivered}, starts, deltas, gif_runs


def gaps(events):
    """[(start, end, kind of the event that ends it)]: 'typed' for a message the user typed, 'model' for
    a model reply (the gap was generation time), 'result' for a tool result or a notification."""
    events = sorted(events)
    return [(a[0], b[0], b[1]) for a, b in zip(events, events[1:])]


def phase_section(markers, events):
    bounds = [markers[k] for k in ("t0", "send", "parts", "assembly", "delta", "render", "end")]
    all_gaps = gaps(events)
    rows = []
    for name, (a, b) in zip(PHASES, zip(bounds, bounds[1:])):
        active = idle_user = idle_job = timedelta()
        for g0, g1, kind in all_gaps:
            overlap = max(timedelta(), min(b, g1) - max(a, g0))
            if kind == "model" or g1 - g0 <= IDLE_GAP:
                active += overlap
            elif kind == "typed":
                idle_user += overlap
            else:
                idle_job += overlap
        rows.append([name, hhmm(a), hhmm(b), f"{minutes(b - a):.1f}", f"{minutes(active):.1f}",
                     f"{minutes(idle_user):.1f}", f"{minutes(idle_job):.1f}"])
    wall = markers["end"] - markers["t0"]
    sums = [sum(float(r[i]) for r in rows) for i in (3, 4, 5, 6)]
    rows.append(["**total**", hhmm(bounds[0]), hhmm(bounds[-1]), *(f"**{s:.1f}**" for s in sums)])
    lines = ["## Wall-clock per phase (minutes, UTC)", "",
             f"Active = time between transcript events (main + subagents) at most {IDLE_GAP.seconds // 60} min apart, "
             "plus any gap that ends with a model reply (the model was generating). "
             "Idle = longer gaps that end otherwise: *user* when the gap ends with a message the user typed, *job* when it "
             "ends with a tool result, a background job or a subagent reporting back.", ""]
    lines += table(["phase", "from", "to", "wall", "active", "idle (user)", "idle (job)"], rows)
    lines += ["", "Phase boundaries: first reply = the prompt to the user's \"Send\"; specs = \"Send\" to the first subagent; "
              "parts = first part subagent to the assembly subagent; assembly = the assembly subagent's run; "
              "link-rod delta = its hand-back to the first render; render = first `make_gif.py` to the GIF delivered."]
    return lines, rows


def tool_section(main, agents, markers):
    bounds = [markers[k] for k in ("t0", "send", "parts", "assembly", "delta", "render", "end")]
    main_calls = tool_uses(main)
    agent_calls = [c for a in agents for c in tool_uses(a["records"])]
    rows = []
    for name, (a, b) in zip(PHASES, zip(bounds, bounds[1:])):
        def inside(calls):
            return [bl for t, bl in calls if a <= t < b]
        mine, theirs = inside(main_calls), inside(agent_calls)
        sw = [bl for bl in mine + theirs if bl["name"].startswith("mcp__solidworks")]
        rows.append([name, len(mine), len(theirs), len(sw)])
    rows.append(["**total**", *(f"**{sum(r[i] for r in rows)}**" for i in (1, 2, 3))])
    return ["## Tool calls per phase", "",
            f"Main-session calls before the prompt's first record and after the GIF delivery are not counted "
            f"({len(main_calls)} in the file, {sum(r[1] for r in rows[:-1])} in the phases). "
            "\"SolidWorks MCP\" is the part of main + subagent calls that went to the solidworks-hjbaard server.", "",
            *table(["phase", "main", "subagents", "of which SolidWorks MCP"], rows)]


def count_section(build):
    parts = sorted(p for p in build.glob("radial5-*-v1.txt") if "assembly" not in p.name)
    expect = {p.name: re.search(r"^EXPECT: (.*)$", p.read_text(encoding="utf-8"), re.M).group(1) for p in parts}
    features = {n: int(re.search(r"(\d+) features?", e).group(1)) for n, e in expect.items()}
    assembly = (build / "radial5-engine-v2.assembly.txt").read_text(encoding="utf-8")
    mate_block = assembly.split("MATES:")[1].split("\nDRIVER:")[0]
    final = re.search(r"EXPECT: (\d+) components · (\d+) mates", assembly)
    suffixes = Counter(p.suffix.lower() for p in build.iterdir() if not p.name.startswith("~$"))
    rows = [["part designs (one spec each)", len(parts)],
            ["features, summed over the part specs' EXPECT", sum(features.values())],
            ["instances in the assembly (EXPECT)", final.group(1)],
            ["mates in the assembly (EXPECT)", final.group(2)],
            ["mate lines in the assembly spec", len([l for l in mate_block.splitlines() if l.strip() and l.startswith("  ")])],
            ["files in build/", sum(suffixes.values())]]
    rows += [[f"  {ext} files", n] for ext, n in sorted(suffixes.items())]
    return ["## Counts", "", "Read from the files in `build/` (the link-rod spec is the v1 one; v2 has the same feature count).", "",
            *table(["what", "count"], rows)]


def deviation_section(main, agents, deltas, gif_runs, markers):
    calls = tool_uses(main)
    lines = ["## Deviations", ""]
    first_check = next(a for a in agents if a["start"] == markers["assembly"])
    final = [b["input"]["message"] for r in first_check["records"] if r.get("type") == "assistant"
             for b in r["message"]["content"] if b.get("type") == "tool_use" and b["name"] == "SubagentHandback"][-1]
    fail = [l.strip() for l in final.splitlines() if re.search(r"fail|interfer", l, re.I)][:2]
    lines += ["**Link-rod v2 delta.** The assembly subagent's report (" + hhmm(first_check["end"]) + " UTC) failed the "
              "no-interference EXPECT:", ""] + [f"> {l}" for l in fail] + [""]
    lines += [f"The delta took {minutes(markers['render'] - markers['delta']):.1f} min from that report to the render; "
              f"subagents run for it: " + ", ".join(f"{a['meta']['description']} ({minutes(a['end'] - a['start']):.1f} min)" for a in deltas) + ".", ""]

    started = {}
    for r in main:
        if r.get("type") == "user" and not r.get("isMeta") and isinstance(r["message"]["content"], list):
            for b in r["message"]["content"]:
                m = re.search(r"background with ID: (\w+)", text_of(b.get("content", ""))) if b.get("type") == "tool_result" else None
                if m:
                    started[b["tool_use_id"]] = m.group(1)
    finished = {}
    for r in main:
        if r.get("type") == "queue-operation" and r.get("operation") == "enqueue":
            m = re.search(r"<task-id>(\w+)</task-id>", r["content"])
            if m:
                finished[m.group(1)] = when(r)
    rows = []
    for t, b in gif_runs:
        end = finished.get(started.get(b["id"]))
        rows.append([hhmm(t), hhmm(end) if end else "?", f"{minutes(end - t):.1f}" if end else "?"])
    lines += ["**Render runs** (every `make_gif.py` call in the session):", "",
              *table(["started", "finished", "minutes"], rows), ""]

    def result_line(pattern):
        for r in main:
            if r.get("type") == "user" and when(r) >= markers["render"] and isinstance(r["message"]["content"], list):
                for b in r["message"]["content"]:
                    found = re.search(".*(?:" + pattern + ").*", text_of(b.get("content", ""))) if b.get("type") == "tool_result" else None
                    if found:
                        return when(r), found.group(0).strip()[:110].replace("\ufffd", "?")
        return None

    rows = []
    for label, pattern in (("gen_py cache", r"AttributeError.*_FlagAsMethod|_FlagAsMethod.*AttributeError"), ("SolidWorks RPC drop", r"servidor RPC|RPC server")):
        hit = result_line(pattern)
        if hit:
            rows.append([label, hhmm(hit[0]), f"`{hit[1]}`"])
    rows += [["second turn frozen, frames patched", hhmm(t), f"`{b['input'].get('description', '')}`"]
             for t, b in calls if re.search("frozen", b["input"].get("description", ""))]
    restarts = [(t, b) for t, b in calls if "SLDWORKS.exe" in json.dumps(b["input"]) and "Start-Process" in json.dumps(b["input"])]
    rows += [["SolidWorks restart", hhmm(t), f"`{b['input'].get('description', '')}`"] for t, b in restarts[-1:]]
    lines += ["**Renderer retries and repairs**, with the first transcript line that shows each:", "",
              *table(["event", "UTC", "evidence"], sorted(rows, key=lambda r: r[1]))]
    return lines


def context_line(main):
    compactions = [r for r in main if r.get("type") == "system" and r.get("subtype") == "compact_boundary"]
    return [f"**Context compactions in the main session:** {len(compactions)}" + "".join(
        f" (at {hhmm(when(r))} UTC, {r['compactMetadata']['preTokens']:,} tokens before, {r['compactMetadata']['postTokens']:,} after)"
        for r in compactions) + ".", ""]


def intervention_section(main, markers):
    typed = [(t, m) for t, m in typed_messages(main) if t > markers["send"]]
    approvals = [t for t, _ in typed_messages(main)]
    refusals = 0
    for r in main:
        if r.get("type") == "user" and isinstance(r["message"]["content"], list):
            for b in r["message"]["content"]:
                if b.get("type") == "tool_result" and re.search(r"doesn't want to proceed|user rejected|has been denied", text_of(b.get("content", ""))):
                    refusals += 1
    lines = ["## Interventions", "",
             f"Messages the user typed: {len(approvals)} in all (the prompt, then \"Send\" at {hhmm(markers['send'])} UTC). "
             f"Typed after \"Send\": {len(typed)}. Tool calls refused by the user: {refusals}. "
             "Permission approvals leave no trace in the transcript, so none can be counted or excluded here.", ""]
    lines += [f"- {hhmm(t)} UTC: \"{m.strip()}\"" for t, m in typed] or ["None: nothing was typed after \"Send\" except the harness's own notifications."]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--session", type=Path, default=SESSION)
    parser.add_argument("--build", type=Path, default=Path(__file__).parent / "build")
    args = parser.parse_args()
    main_records = read(args.session)
    agents = load_subagents(args.session.with_suffix("") / "subagents")
    markers, _, deltas, gif_runs = find_markers(main_records, agents)
    kinds = {"assistant": "model", "user": "result"}
    events = [(when(r), kinds[r["type"]]) for r in main_records if r.get("type") in kinds]
    events += [(t, "typed") for t, _ in typed_messages(main_records)]
    events += [(when(r), kinds[r["type"]]) for a in agents for r in a["records"] if r.get("type") in kinds]
    token_lines, _ = token_section(main_records, tokens(main_records, markers["end"]), agents, markers["end"])
    phase_lines, _ = phase_section(markers, events)
    sys.stdout.reconfigure(encoding="utf-8")
    print("# Radial engine showcase: statistics\n")
    print(f"Source: `{args.session.name}` and {len(agents)} subagent transcripts. Generated by `stats.py`; "
          "every figure below is computed from those files and `build/`.\n")
    for block in (token_lines, phase_lines, tool_section(main_records, agents, markers), count_section(args.build),
                  deviation_section(main_records, agents, deltas, gif_runs, markers) + context_line(main_records), intervention_section(main_records, markers)):
        print("\n".join(block) + "\n")


if __name__ == "__main__":
    main()
