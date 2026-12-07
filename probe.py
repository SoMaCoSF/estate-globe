#!/usr/bin/env python3
"""Probe every estate site once and record what was actually measured.

One polite GET per unique URL (redirects followed, 10s timeout, body
read in full up to a 32 MB safety cap). For each URL we record the HTTP
status, the total wall-clock time of the fetch, and the number of body
bytes downloaded. The per-site PROBE RATE the globe displays is derived
from those two numbers only:

    rate (KB/s) = bytes downloaded / total fetch time in milliseconds
                (= bytes per millisecond = kilobytes per second, KB = 1000 B)

A URL that cannot be fetched at all (DNS, TLS, timeout, refusal)
records ok=False and rate 0. An HTTP error status still counts as a
measurement: the status is recorded beside the rate on the card.

Results land in assets/probe.json. build_data.py runs this probe as
part of the build and bakes the measured fields into assets/nodes.js;
run with --no-probe there to reuse the last probe.json instead.
Standalone use:  python3 probe.py   (probes the registry directly)
"""
import concurrent.futures, json, pathlib, sys, time
import urllib.request, urllib.error
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).parent
REG = pathlib.Path.home() / "workspace/sites/imbuuid-registry/registry.json"
OUT = HERE / "assets/probe.json"
TIMEOUT = 10
MAX_BYTES = 32 * 1024 * 1024
WORKERS = 12
UA = "estate-globe-probe/1.0 (single measurement fetch; contact: estate registry build)"

def probe_one(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            n = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                n += len(chunk)
                if n >= MAX_BYTES:
                    break
            status = resp.status
        ms = (time.perf_counter() - t0) * 1000.0
        return {"status": status, "total_ms": round(ms, 1), "bytes": n,
                "rate_kbs": round(n / ms, 2) if ms > 0 else 0.0,
                "ok": True, "error": None}
    except urllib.error.HTTPError as e:
        # an HTTP error status is still a completed fetch: read what came back
        try:
            body = e.read()
            n = len(body)
        except Exception:
            n = 0
        ms = (time.perf_counter() - t0) * 1000.0
        return {"status": e.code, "total_ms": round(ms, 1), "bytes": n,
                "rate_kbs": round(n / ms, 2) if ms > 0 else 0.0,
                "ok": True, "error": None}
    except Exception as e:
        ms = (time.perf_counter() - t0) * 1000.0
        return {"status": None, "total_ms": round(ms, 1), "bytes": 0,
                "rate_kbs": 0.0, "ok": False,
                "error": f"{type(e).__name__}: {e}"[:160]}

def run_probe(urls):
    """Probe each unique URL once. Returns the probe document dict."""
    uniq = sorted({u for u in urls if u})
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(probe_one, u): u for u in uniq}
        for f in concurrent.futures.as_completed(futs):
            results[futs[f]] = f.result()
    doc = {
        "probed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "metric": "probe rate = bytes downloaded / total fetch time "
                  "(one GET per site, redirects followed, 10s timeout); "
                  "rate_kbs = bytes / total_ms",
        "sites": len(uniq),
        "reachable": sum(1 for r in results.values() if r["ok"]),
        "unreachable": sum(1 for r in results.values() if not r["ok"]),
        "results": results,
    }
    OUT.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return doc

def load_probe():
    return json.loads(OUT.read_text())

if __name__ == "__main__":
    d = json.loads(REG.read_text())
    urls = [r.get("url") or "" for r in d["records"]]
    doc = run_probe(urls)
    print(f"probed {doc['sites']} urls at {doc['probed_at']}: "
          f"{doc['reachable']} reachable, {doc['unreachable']} unreachable")
    print(f"wrote {OUT}")
