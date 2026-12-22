"""What build.py saved, so that a rerun skips what is up to date and never overwrites a file changed by hand."""
import hashlib
import json

RECORD = ".build.json"  # next to the files: {name: {"file": hash of the file, "source": hash of what it was built from,
#                          "ties": {dimension: expression on the interface sizes}, when it has any}}


def digest(*chunks):
    return hashlib.sha1(b"\0".join(chunks)).hexdigest()


def record(out):
    """{"file": hash, "source": hash} of the last save of this file, or {}."""
    path = out.parent / RECORD
    return json.loads(path.read_text(encoding="utf-8")).get(out.name, {}) if path.exists() else {}


def remember(out, source, ties=None):
    path = out.parent / RECORD
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    entry = {"file": digest(out.read_bytes()), "source": source, **({"ties": ties} if ties else {})}
    path.write_text(json.dumps({**known, out.name: entry}, indent=1), encoding="utf-8")


def standing(out, source, source_time):
    """build, skip (up to date) or keep (not ours to overwrite), with what to say."""
    if not out.exists():
        return "build", ""
    saved = record(out)
    if saved and saved["file"] != digest(out.read_bytes()):
        return "keep", "changed in SolidWorks since the build"
    if saved:
        return ("skip", "") if saved["source"] == source else ("build", "")
    if out.stat().st_mtime >= source_time:
        return "skip", ""
    return "keep", "not saved by this script"
