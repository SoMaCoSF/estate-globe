#!/usr/bin/env python3
"""SOM-DOC-11157 Phase C — prep TeleGeography submarine cable data for the globe.
Source: TeleGeography Submarine Cable Map public API (fetched live, see provenance).
License: CC BY-NC-SA 3.0 — attribution + NonCommercial + ShareAlike. The output
carries the credit and license in its own header; coordinates rounded to 2dp
(~1.1 km) as a display adaptation under ShareAlike."""
import json, sys

cables = json.load(open('/tmp/cable-geo.json'))
landing = json.load(open('/tmp/landing-geo.json'))

def rnd(pt):
    return [round(pt[0], 2), round(pt[1], 2)]

out_cables = []
for f in cables['features']:
    g = f.get('geometry') or {}
    props = f.get('properties') or {}
    lines = []
    if g.get('type') == 'LineString':
        lines = [g['coordinates']]
    elif g.get('type') == 'MultiLineString':
        lines = g['coordinates']
    segs = []
    for line in lines:
        pts = [rnd(p) for p in line]
        # drop consecutive duplicates after rounding
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i-1]]
        if len(pts) >= 2:
            segs.append(pts)
    if segs:
        out_cables.append({"name": props.get('name', ''), "id": props.get('id', ''), "segments": segs})

out_lp = []
for f in landing['features']:
    g = f.get('geometry') or {}
    if g.get('type') == 'Point':
        props = f.get('properties') or {}
        out_lp.append({"name": props.get('name', ''), "coord": rnd(g['coordinates'])})

out = {
    "provenance": {
        "dataset": "TeleGeography Submarine Cable Map",
        "credit": "© TeleGeography — submarinecablemap.com",
        "license": "CC BY-NC-SA 3.0 (Attribution-NonCommercial-ShareAlike)",
        "source_urls": [
            "https://www.submarinecablemap.com/api/v3/cable/cable-geo.json",
            "https://www.submarinecablemap.com/api/v3/landing-point/landing-point-geo.json"
        ],
        "adaptation": "Coordinates rounded to 2 decimal places for globe display; cable names and route geometry otherwise as published. The richer structured dataset is licensed separately by TeleGeography.",
        "stamp": "SOM-DOC-11157"
    },
    "cable_count": len(out_cables),
    "landing_count": len(out_lp),
    "cables": out_cables,
    "landing_points": out_lp
}
json.dump(out, open('/home/hatch/workspace/estate-globe/topics/data/cables.json', 'w'), separators=(',', ':'))
print("cables", len(out_cables), "landing", len(out_lp))
