#!/usr/bin/env python3
"""
SOM-DOC-11161 — DC/SCPM layer extraction for the estate globe /topics/ view.

Source of record: ~/workspace/supply-map/data/elements.geojson
(the SCPM supply-map build, SOM-DOC-10778) + its SUMMARY.json.

Extracts the LOCATED point records (datacenters, power plants, cable landing
points, water rights) into topics/data/scpm.json with per-record provenance.
Cable LineStrings in the source are NOT extracted: the globe's cables stratum
is TeleGeography's (SOM-DOC-11157) and routes are not double-drawn. Records
that carry no coordinates do not exist in this source's point set; other SCPM
corpora with no geography (permit firehose, DC BOM company atlas) are out of
scope for a globe layer and are named in BUILD-NOTE-11161.md, not extracted.

No grade is invented: the source carries no per-record evidence grade, so the
layer renders records as registry elements at source standing; the grade_note
in the output says exactly that.

Run: python3 ~/workspace/estate-globe/topics/build_scpm.py
"""
import json, sys, datetime, pathlib

SRC = pathlib.Path.home() / "workspace/supply-map/data/elements.geojson"
SUM = pathlib.Path.home() / "workspace/supply-map/data/SUMMARY.json"
OUT = pathlib.Path(__file__).parent / "data" / "scpm.json"

KINDS = ["dc", "power", "landing", "water"]

def main():
    data = json.loads(SRC.read_text())
    summary = json.loads(SUM.read_text())
    points = []
    counts = {k: 0 for k in KINDS}
    gloss_default = {}
    for f in data["features"]:
        p = f["properties"]
        t = p.get("type")
        if t not in KINDS:
            continue  # cable routes: excluded by design (see docstring)
        g = f["geometry"]
        if g["type"] != "Point":
            print(f"FATAL: {t} feature is not a Point", file=sys.stderr); sys.exit(1)
        lon, lat = g["coordinates"]
        gloss_default.setdefault(t, p.get("gloss", ""))
        rec = [round(lon, 4), round(lat, 4), t, p.get("name", ""),
               p.get("geohex_cell"), p.get("uuid")]
        extra = {}
        if t == "power" and p.get("fuel"): extra["fuel"] = p["fuel"]
        if t == "water":
            for k in ("right_id", "owner", "right_type", "status"):
                if p.get(k): extra[k] = p[k]
        if p.get("gloss") and p["gloss"] != gloss_default[t]:
            extra["gloss"] = p["gloss"]
        rec.append(extra if extra else None)
        points.append(rec)
        counts[t] += 1
    total = sum(counts.values())
    # Reconcile against the source's own summary — the extraction ships only if it ties out.
    bt = summary["by_type"]
    for k in KINDS:
        assert counts[k] == bt[k], f"count mismatch {k}: {counts[k]} != SUMMARY {bt[k]}"
    assert total == summary["points_assigned"], f"total {total} != points_assigned {summary['points_assigned']}"
    assert total + summary["cable_routes"] == summary["elements_total"]
    out = {
        "layer": "DC / SCPM — THE SUPPLY-CHAIN MAP",
        "stamp": "SOM-DOC-11161",
        "source": {
            "file": "supply-map/data/elements.geojson",
            "build": "SCPM supply-map build (SOM-DOC-10778)",
            "summary_file": "supply-map/data/SUMMARY.json",
            "sources_named_by_build": summary["sources"],
            "payload_frozen": "registry payloads frozen 2026-09-17 (dc, cables) and 2026-10-01 (water rights)",
            "extracted_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "extractor": "estate-globe/topics/build_scpm.py",
        },
        "grade_note": ("The source records carry no per-record evidence grade; they render as registry "
                       "elements at source standing — payload frozen at the dates above. Water rights "
                       "additionally carry their payload UUID and license status from the source record. "
                       "GeoHex cells are the source's own gh7 cells (geohex.js v1.1.0 codec named in the "
                       "build summary), not the rustgis-geohex L-lattice used by the topic layer."),
        "counts": {**counts, "total": total,
                   "source_elements_total": summary["elements_total"],
                   "source_cable_routes_not_extracted": summary["cable_routes"]},
        "kinds": KINDS,
        "gloss_by_kind": gloss_default,
        # point record: [lon, lat, kind, name, geohex_cell, uuid, extra|null]
        "points": points,
    }
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {OUT} — {total} points {counts} — {OUT.stat().st_size/1e6:.2f} MB")

if __name__ == "__main__":
    main()
