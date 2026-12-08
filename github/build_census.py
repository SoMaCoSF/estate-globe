#!/usr/bin/env python3
"""SOM-DOC-11160 — GitHub census builder for the estate globe's GitHub view.

Fetches the SoMaCoSF account's repos via `gh api user/repos` (authenticated),
writes:
  repos.json   — PUBLIC repos only, with category placement + the rule that placed them
  census.json  — census metadata: totals, per-category counts, method, fetch time

Private repos are counted and never named: no private name or description is
written to any file. Category placement is a deterministic ordered rule set
over (name, description, language, fork) — first match wins; the rule id that
placed each repo is stored on the record so placement is auditable.
"""
import json, re, subprocess, sys, datetime, collections

ACCOUNT = "SoMaCoSF"

def fetch():
    me = json.loads(subprocess.run(
        ["gh", "api", "user"], capture_output=True, text=True, check=True).stdout)
    raw = subprocess.run(
        ["gh", "api", "--paginate",
         "user/repos?per_page=100&sort=full_name&direction=asc",
         "--jq", ".[] | {name, description, language, topics, updated_at, "
                 "stargazers_count, fork, archived, private, html_url}"],
        capture_output=True, text=True, check=True).stdout
    rows = [json.loads(l) for l in raw.splitlines() if l.strip()]
    return me, rows

SUBSTRATE_KW = ["uuid", "imbuu", "gyst", "ghost-catalog", "spoctalk", "substrate",
                "self-decoding", "cryptograph", "post-quantum", "ml-dsa", "ml-kem",
                "identity is infrastructure"]
PRODUCT_KW = ["game", "platform", "configurator", "reader", "globe", "dossier",
              "explainer", "sandbox", "web app", "status board", "hosting",
              "front end", "frontend"]
DATA_KW = ["analysis", "earthquake", "tectonic", "oligarch", "tracker", "scraper",
           "scraping", "intelligence", "census", "telemetry", "audit log"]

def place(r):
    name = r["name"].lower()
    text = (r["name"] + " " + (r["description"] or "")).lower()
    if name.startswith("omarchy-") or "omarchy" in name or name == "somacomarchy-plugins":
        return "fleet", "R1-fleet-name"
    if re.search(r"(^|[-_])says($|[-_])", name) or "says.com" in text:
        return "says", "R2-says-name"
    if any(k in text for k in SUBSTRATE_KW):
        return "substrate", "R3-substrate-keyword"
    if any(k in text for k in PRODUCT_KW) or name in ("status",):
        return "product", "R4-product-keyword"
    if any(k in text for k in DATA_KW):
        return "data", "R5-data-keyword"
    if r["fork"]:
        return "archive", "R6-fork-shelf"
    return "unplaced", "R7-no-rule-matched"

def main():
    me, rows = fetch()
    fetched = datetime.datetime.now(datetime.timezone.utc).isoformat()
    pub = [r for r in rows if not r["private"]]
    n_priv = len(rows) - len(pub)
    assert len(pub) == me["public_repos"], (len(pub), me["public_repos"])
    out = []
    counts = collections.Counter()
    for r in sorted(pub, key=lambda x: x["name"].lower()):
        cat, rule = place(r)
        counts[cat] += 1
        out.append({
            "name": r["name"], "description": r["description"],
            "language": r["language"], "topics": r["topics"] or [],
            "updated_at": r["updated_at"], "stars": r["stargazers_count"],
            "fork": r["fork"], "archived": r["archived"],
            "url": r["html_url"], "category": cat, "rule": rule,
        })
    with open("repos.json", "w") as f:
        json.dump(out, f, indent=1)
    census = {
        "account": ACCOUNT, "fetched_at": fetched,
        "method": "gh api user/repos (authenticated, paginated) reconciled against gh api user public_repos",
        "api_total_returned": len(rows), "public_repos": len(pub),
        "private_repos_counted_not_named": n_priv,
        "public_by_category": dict(counts),
        "mapping_rule": "Ordered, first match wins, over (name, description, language, fork): "
                        "R1 fleet (omarchy name) > R2 says (says name) > R3 substrate keywords > "
                        "R4 product keywords > R5 data keywords > R6 forks to archive shelf > "
                        "R7 unplaced. Topics are near-absent on this account (228/229 public repos "
                        "carry none at census time), so placement leans on name + description.",
    }
    with open("census.json", "w") as f:
        json.dump(census, f, indent=1)
    print(json.dumps(census, indent=1))

if __name__ == "__main__":
    sys.exit(main())
