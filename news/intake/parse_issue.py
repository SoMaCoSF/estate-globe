#!/usr/bin/env python3
"""parse_issue.py — SOM-DOC-11165 newsletter intake parser.

Takes one newsletter issue in the intake text format (header lines, `## `
section headings, one item per paragraph) plus an optional annotations
sidecar, and emits records in the news emission contract
(somaco.news-records/1), together with the rustgis-geohex seating inputs
(cities + topics files) for the records that carry a place.

The honesty rules are enforced here, not by convention:
  * an amount is a record field only if a $ figure is literally present in
    the item text (regex-extracted, then re-asserted against the text);
  * a place exists only when the annotations assert one WITH a basis and
    an anchor defined in the same sidecar — the parser never derives a
    place from a company name, and an unannotated item is unplaced;
  * heat is a display/seating derivation whose formula and basis are
    printed on every record — it is not a fact about the world.

Usage:
  python3 parse_issue.py ISSUE.txt [ISSUE.annotations.json] --out DIR \
      [--emitted-at ISO8601]
Writes DIR/<issue-slug>.records.json, .cities.json, .topics.json.
"""
import json
import math
import re
import sys
from pathlib import Path

VERBS = {
    "raised", "came", "released", "introduced", "expanded", "called",
    "designated", "unsealed", "announced", "finished", "made", "builds",
    "connects", "helps", "led",
}
SECTION_SLUGS = {
    "who raised today": "funding",
    "funding": "funding",
    "models and developer tools": "models-tools",
    "releases": "models-tools",
    "ai at work": "ai-at-work",
    "policy and chips": "policy",
}
AMOUNT_RE = re.compile(r"\$(\d+(?:\.\d+)?)\s*([MB])\b")
TOTAL_RE = re.compile(r"total funding to\s*$", re.IGNORECASE)


def slugify(s: str) -> str:
    s = s.strip().lstrip("@").lower()
    s = re.sub(r"^the\s+", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def sentences(text: str) -> list:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def raw_subject(item: str) -> str:
    """Leading subject of the item: an @handle, or capitalized tokens up to
    the first known verb. A heuristic — annotations carry the display name;
    this only seeds the record id and the unannotated fallback."""
    toks = item.split()
    if toks and toks[0].startswith("@"):
        return toks[0]
    out = []
    for t in toks[:5]:
        if t.lower().strip(",.") in VERBS:
            break
        out.append(t)
        if len(out) >= 4:
            break
    return " ".join(out) or toks[0]


def extract_amounts(item: str):
    """(amount_usd_m, amount_text, total_funding_usd_m). The amount is the
    first $ figure in the item that is not a 'total funding to' figure and
    not a later valuation/context figure. $ figures with no M/B suffix
    (per-token prices, flat fees) never match AMOUNT_RE."""
    amount = amount_text = total = None
    for m in AMOUNT_RE.finditer(item):
        before = item[max(0, m.start() - 40):m.start()]
        val = float(m.group(1)) * (1000.0 if m.group(2) == "B" else 1.0)
        if TOTAL_RE.search(before):
            total = val
        elif amount is None:
            amount, amount_text = val, m.group(0)
    return amount, amount_text, total


def parse_issue(text: str, annotations: dict) -> dict:
    lines = text.splitlines()
    header = {}
    i = 0
    while i < len(lines):
        m = re.match(r"^(SOURCE|ISSUE|DATE|URL|TALLY):\s*(.*)$", lines[i])
        if not m:
            break
        header[m.group(1).lower()] = m.group(2).strip()
        i += 1
    for k in ("source", "issue", "date", "url"):
        if k not in header:
            raise ValueError(f"issue header missing {k.upper()}: line")

    items = []  # (section_name, paragraph)
    section = None
    buf = []
    def flush():
        if buf and section is not None:
            items.append((section, " ".join(x.strip() for x in buf if x.strip())))
    for ln in lines[i:]:
        if ln.startswith("## "):
            flush(); buf = []
            section = ln[3:].strip()
        elif ln.strip() == "":
            flush(); buf = []
        else:
            buf.append(ln)
    flush()
    if not items:
        raise ValueError("no items parsed — format is ## sections + paragraphs")

    ann_records = annotations.get("records", {})
    anchors = annotations.get("anchors", {})
    claimed = {}
    records = []
    for section_name, item in items:
        subj = raw_subject(item)
        derived = slugify(subj)
        # annotation binding: explicit match substring wins, else slug key
        key = None
        for k, ann in ann_records.items():
            if ann.get("match") and ann["match"] in item:
                if key is not None:
                    raise ValueError(f"two annotations claim item: {item[:60]}")
                key = k
        if key is None and derived in ann_records:
            key = derived
        ann = ann_records.get(key, {}) if key else {}
        if key:
            if key in claimed:
                raise ValueError(f"annotation {key} claims two items")
            claimed[key] = item
        rid = key or derived
        amount, amount_text, total = extract_amounts(item)
        if amount is not None:
            assert amount_text in item, "amount must trace to item text"
        sents = sentences(item)
        rec = {
            "id": rid,
            "source": header["source"],
            "issue": header["date"] + "-" + header["source"],
            "section": SECTION_SLUGS.get(section_name.lower(), slugify(section_name)),
            "section_name": section_name,
            "company": ann.get("company") or subj,
            "headline": ann.get("headline") or (sents[0][:90] if sents else rid),
            "gloss": " ".join(sents[:2]),
            "amount_usd_m": amount,
            "amount_text": amount_text,
            "total_funding_usd_m": total,
            "sector": ann.get("sector"),
            "place": ann.get("place"),
            "place_basis": ann.get("place_basis"),
            "place_anchor": ann.get("place_anchor"),
            "cross_links": ann.get("cross_links", []),
            "source_url": header["url"],
            "item_text": item,
        }
        if rec["place"] is not None:
            if not rec["place_basis"] or not rec["place_anchor"]:
                raise ValueError(f"{rid}: a place requires place_basis + place_anchor")
            if rec["place_anchor"] not in anchors:
                raise ValueError(f"{rid}: anchor {rec['place_anchor']} not defined in sidecar")
        records.append(rec)
    ids = {r["id"] for r in records}
    for k in ann_records:
        if k not in ids:
            raise ValueError(f"annotation {k} matched no item")

    # heat: log-scaled amount share within the issue's funding items;
    # baseline for items with no amount. A derivation, printed per record.
    amounts = [r["amount_usd_m"] for r in records if r["amount_usd_m"]]
    if amounts:
        lo, hi = math.log(min(amounts)), math.log(max(amounts))
    for r in records:
        if r["amount_usd_m"]:
            share = 0.0 if hi == lo else (math.log(r["amount_usd_m"]) - lo) / (hi - lo)
            r["heat"] = round(0.15 + 0.8 * share, 3)
            r["heat_basis"] = (f"amount ${r['amount_usd_m']:g}M of this issue's funding items "
                               f"(${min(amounts):g}M–${max(amounts):g}M), log-scaled into "
                               f"[0.15, 0.95] — a display derivation, not a measured metric")
        else:
            r["heat"] = 0.1
            r["heat_basis"] = ("no amount stated in the item; baseline seating weight 0.10 — "
                               "prism height for this record is not a claim")

    # tally reconciliation: the issue's funding-section sum must equal one of
    # the $ figures its own TALLY line states.
    funding_sum = round(sum(r["amount_usd_m"] or 0 for r in records
                            if r["section"] == "funding"), 4)
    tally_figs = [float(m.group(1)) * (1000.0 if m.group(2) == "B" else 1.0)
                  for m in AMOUNT_RE.finditer(header.get("tally", ""))]
    issue = {
        "id": records[0]["issue"],
        "source": header["source"],
        "title": header["issue"],
        "date": header["date"],
        "url": header["url"],
        "tally_text": header.get("tally", ""),
        "tally_figures_usd_m": tally_figs,
        "funding_sum_usd_m": funding_sum,
        "item_count": len(records),
    }
    if tally_figs and funding_sum not in tally_figs:
        raise ValueError(f"tally check failed: funding items sum to {funding_sum}, "
                         f"TALLY states {tally_figs}")
    return {"issue": issue, "records": records, "anchors": anchors}


def main(argv):
    args, opts = [], {}
    it = iter(range(1, len(argv)))
    for idx in it:
        a = argv[idx]
        if a.startswith("--"):
            if "=" in a:
                k, v = a[2:].split("=", 1)
            else:
                k, v = a[2:], argv[idx + 1]
                next(it)
            opts[k] = v
        else:
            args.append(a)
    issue_path = Path(args[0])
    ann = {}
    if len(args) > 1:
        ann = json.loads(Path(args[1]).read_text())
    parsed = parse_issue(issue_path.read_text(), ann)
    out = Path(opts.get("out", "."))
    out.mkdir(parents=True, exist_ok=True)
    slug = parsed["issue"]["id"]
    emitted_at = opts.get("emitted-at", "")
    records_out = {
        "emission": "somaco.news-records/1",
        "stamp": "SOM-DOC-11165",
        "emitted_at": emitted_at,
        "issue": parsed["issue"],
        "records": parsed["records"],
    }
    (out / f"{slug}.records.json").write_text(json.dumps(records_out, indent=1) + "\n")
    # geohex seating inputs: placed records only, one anchor = one city
    used = {r["place_anchor"] for r in parsed["records"] if r["place"]}
    cities = [{"city": a, "lat": parsed["anchors"][a]["lat"], "lon": parsed["anchors"][a]["lon"]}
              for a in sorted(used)]
    topics = [{
        "city": r["place_anchor"], "id": r["id"], "topic": r["headline"],
        "gloss": r["gloss"], "heat": r["heat"], "heat_basis": r["heat_basis"],
        "source_url": r["source_url"], "place": r["place"],
        "category": r["section"], "emitted_at": emitted_at,
    } for r in parsed["records"] if r["place"]]
    (out / f"{slug}.cities.json").write_text(json.dumps(cities, indent=1) + "\n")
    (out / f"{slug}.topics.json").write_text(
        json.dumps({"emitted_at": emitted_at, "records": topics}, indent=1) + "\n")
    placed = sum(1 for r in parsed["records"] if r["place"])
    print(f"issue {slug}: {len(parsed['records'])} records, {placed} placed, "
          f"funding sum ${parsed['issue']['funding_sum_usd_m']:g}M "
          f"(tally figures {parsed['issue']['tally_figures_usd_m']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
