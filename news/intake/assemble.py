#!/usr/bin/env python3
"""assemble.py — SOM-DOC-11165. Joins parsed issue records with their
rustgis-geohex assignments and the sources ledger into the single data
file the /news view reads: news/data/news.json.

A record with no assignment keeps cell = null and renders in the source
rail — the assembler never seats a record the parser left unplaced.

Usage: python3 assemble.py OUT_DIR LEDGER_JSON DATA_JSON [more records...]
  (each records file's assignments are read from OUT_DIR/geohex-<slug>/,
   or pass --geohex DIR to use one shared geohex output directory)
"""
import json
import sys
from pathlib import Path


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    opts = {}
    for i, a in enumerate(argv[1:]):
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            opts[k] = v
    out_dir = Path(args[0])
    ledger = json.loads(Path(args[1]).read_text())
    records_files = [Path(p) for p in args[3:]] if len(args) > 3 else [Path(args[2])]
    data_path = Path(args[2]) if len(args) > 3 else None

    sources = {s["id"]: s for s in ledger["sources"]}
    issues, records, emitted = [], [], ""
    for rf in records_files:
        blob = json.loads(rf.read_text())
        emitted = max(emitted, blob.get("emitted_at", ""))
        issues.append(blob["issue"])
        geo_dir = Path(opts["geohex"]) if "geohex" in opts else out_dir / "geohex"
        assign = {}
        af = geo_dir / "assignments.json"
        if af.exists():
            for a in json.loads(af.read_text())["assignments"]:
                assign[a["id"]] = a["cell"]
        for r in blob["records"]:
            r = dict(r)
            r.pop("item_text", None)
            cell = assign.get(r["id"]) if r["place"] else None
            r["cell"] = cell
            r["lat"] = cell["center"][0] if cell else None
            r["lon"] = cell["center"][1] if cell else None
            r["emitted_at"] = blob["emitted_at"]
            records.append(r)

    # newest issue first; placed records lead within an issue for the rail order
    records.sort(key=lambda r: (r["issue"], 0 if r["cell"] else 1, -r["heat"]))
    out = {
        "emission": "somaco.news-records/1",
        "stamp": "SOM-DOC-11165",
        "emitted_at": emitted,
        "grid": "/topics/data/grid.json",
        "shells": "/topics/data/shells.json",
        "inbox_of_record": ledger["inbox_of_record"],
        "operational_inbox": ledger["operational_inbox"],
        "privacy_rule": ledger["privacy_rule"],
        "census": ledger["census"],
        "sources": [sources[s] for s in
                    sorted(sources, key=lambda s: (sources[s]["status"] != "seeded-active", s))],
        "issues": issues,
        "counts": {
            "records": len(records),
            "placed": sum(1 for r in records if r["cell"]),
            "unplaced": sum(1 for r in records if not r["cell"]),
            "issues": len(issues),
            "sources_in_ledger": len(sources),
            "sources_arriving": sum(1 for s in sources.values()
                                    if s["census"]["found"]),
        },
        "records": records,
    }
    target = data_path or (out_dir / "news.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, indent=1) + "\n")
    print(f"assembled {out['counts']['records']} records "
          f"({out['counts']['placed']} placed, {out['counts']['unplaced']} in rail) "
          f"from {len(issues)} issue(s) -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
