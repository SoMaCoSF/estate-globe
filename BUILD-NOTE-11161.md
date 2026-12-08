<!--
Ghost Catalog
SOM-DOC-11161-v1.0.0
title: TOPICS VIEW — FULL-SCREEN GLOBE, FLOATING PANELS, COMMON NAV, DC/SCPM LAYER
built: 2026-12-08 · founder directive 2026-12-08 09:30 PT
-->

# BUILD NOTE — SOM-DOC-11161 · THE TOPICS VIEW GROWS PANELS AND A SUPPLY-CHAIN LAYER

## TOP HEADER

- **STAMP / VERSION:** SOM-DOC-11161-v1.0.0 · surface changed: `topics/index.html` (rewritten in
  place) + one data file added (`topics/data/scpm.json`) + one extractor added
  (`topics/build_scpm.py`). V1 (`index.html`) and V2 (`v2/index.html`) files changed: **none**
  (see THE MATH). The 11160 gate was checked before any edit: its note existed, commit `3d7616c`
  was pushed, and live `/github/` answered 200 with live `/` and `/topics/` sha-matching local.
- **BUILDER:** Witness crew (subagent), 2026-12-08. Build commands:
  - extract: `python3 ~/workspace/estate-globe/topics/build_scpm.py`
    (reads `~/workspace/supply-map/data/elements.geojson` + `SUMMARY.json`, asserts the
    per-kind counts against the source summary, writes `topics/data/scpm.json`)
  - serve: `python3 -m http.server 8932` (in `~/workspace/estate-globe/`)
  - exercise: `node ~/workspace/tools/shot/verify-11161.mjs http://127.0.0.1:8932` (20 checks)
    and `node ~/workspace/tools/shot/verify-11161-pick.mjs http://127.0.0.1:8932` (SCPM point pick)
  - ship: `git add topics BUILD-NOTE-11161.md && git commit && git push origin main`
    (Vercel project `estate-globe` is GitHub-linked to `SoMaCoSF/estate-globe`; push to main is
    the established deploy route, per 11154/11157/11160.)
- **VALIDATOR:** anyone. Validation commands:
  - Prior views untouched: `sha256sum index.html v2/index.html` must equal
    `4dcba9e89dff39162fabc1abb72a8c91bdfa010faa49d732e604e9b8b9ecde32` /
    `5409d9397c5771ecce661c2558bc95458268bbe3cc7c0507aea45bec02400903` (the 11154/11157/11160 shas).
  - Extraction reconciles: `jq .counts topics/data/scpm.json` =
    dc 4743 + power 10033 + landing 1925 + water 1556 = **18257**, and re-running the extractor
    asserts the same numbers against the source SUMMARY before writing.
  - Panel/URL exercise: run the two verify scripts above — all checks must PASS.
  - Live: `curl -s https://globe.somacosf.com/topics/ | sha256sum` equals the local file's.
- **THE MATH:** SCPM extraction: source elements 20,198 = 18,257 located points + 1,941 cable
  routes (not extracted — the globe's cables stratum is TeleGeography's; routes are not
  double-drawn). Points by kind: 4,743 + 10,033 + 1,925 + 1,556 = **18,257** =
  the source SUMMARY's `points_assigned`, asserted in the extractor. Augment-only on the
  neighbours: v1/v2 sha256 identical before and after (above); `/github/` untouched.

## What the founder asked, and what shipped

The founder's URL was `/topics/?layers=base,nodes,geohex,topics&mode=city&city=newyork` with
the page in a three-column grid. It is now a **full-screen globe** (the canvas is fixed to the
viewport; the header, lede, grade lines, index and shell table moved into panels and a sheet):

- **Floating panels.** The left column (CONTROLS: about, reading mode, layer descriptions,
  legend) and the right column (SELECTION card) are floating panels in the estate panel grammar
  (matte, rule border, letter-spaced small caps, gold reserved for active/selected). Each panel:
  drags by its header and **snaps to the nearest edge** on release; ⇋ docks it to the other
  edge; – **shrinks it to a vertical tab** at its edge; the tab restores it. Panels are 308px
  and never cover the globe's center. On phone widths both panels default shut (tabs at the
  edges, globe unobstructed); the initial fly-to populates the card without popping it open —
  a user pick opens it. Panel state (`panels=controls:left:open,card:right:open,sheet:shut`)
  rides in the URL beside the existing `layers/mode/city/topic` state, so a shared link
  reproduces the exact view — verified by composing a URL and reloading fresh.
- **Common nav, top and bottom.** Top bar: estate identity line + the view switcher, now four
  chips (V1 / V2 / TOPIC LAYER / GITHUB — the GITHUB chip is new here; 11160's page already
  carried the four-chip switcher, this page had three). Bottom control bar: the six layer
  toggles (moved out of the left column; counts ride the chips), the BY CITY / BY TOPIC reading
  switch, SPIN pause, RESET VIEW, INDEX + TABLES (the below-fold content — topic index, shell
  table, components, seams — now a sheet over the globe, which also keeps the no-WebGL fallback
  whole), and the shell readout (SHELL 0 · SURFACE — WGS84 ELLIPSOID · GRID L3 · SEATING L6).
  Data fetches went root-absolute (`/topics/data/…`, `/assets/nodes.js`, `/vendor/…`) per the
  11160 lesson, so `/topics` and `/topics/` behave identically.
- **DC/SCPM layer.** A sixth toggleable stratum: the located records of the estate's SCPM
  supply-map build (SOM-DOC-10778), extracted with provenance (below), rendered as one
  `THREE.Points` cloud per kind — datacenter amber, power pale blue, cable landing teal,
  water right blue — pickable (raycast threshold), with a gold pin on the selected point and a
  card carrying exactly what the record carries: name, kind gloss, recorded position, the
  source's own gh7 GeoHex cell, fuel (power), right id/type/status/owner (water), the payload
  UUID where the source minted one, and the provenance line.

## SCPM extraction — method, counts, provenance

- **Source:** `~/workspace/supply-map/data/elements.geojson` (20,198 features) + `SUMMARY.json`,
  the SCPM supply-map build (SOM-DOC-10778). Its named inputs: `dc-sites.json` (2026-09-17),
  `dc-cables.json` (2026-09-17), `dc-water-{1,2,3}.json` (2026-10-01); registry payloads frozen
  2026-09-17 / 2026-10-01. Every record in `scpm.json` carries this provenance block.
- **Extracted:** the 18,257 Point features — 4,743 datacenters, 10,033 power plants, 1,925 cable
  landing points, 1,556 water rights — as `[lon, lat, kind, name, geohex_cell, uuid, extra]`.
  The extractor asserts each kind count and the total against the source SUMMARY before writing;
  a mismatch fails the build instead of shipping a wrong layer.
- **Not extracted, by design:** the source's 1,941 cable LineStrings (the TeleGeography stratum
  already draws cables; no double-draw). **Not seated, because they carry no geography:** the
  permit firehose (72 records, 0 coordinates — verified in LAYERS-STATUS, SOM-DOC-10927) and the
  DC BOM company atlas (297 entities whose q/r are atlas coordinates in the dc-bom hex atlas,
  not lat/lon). Inventing coordinates for either would be fabrication; the page's seams line
  says they are not drawn.
- **Grades:** the source records carry **no per-record evidence grade**, so none is shown. The
  layer legend, the panel description, and every SCPM card state the standing instead: registry
  element, payload frozen at the source dates. Water rights carry their source status
  (e.g. Licensed) and payload UUID verbatim. GeoHex cells on SCPM cards are the source build's
  own gh7 cells (geohex.js v1.1.0 codec named in its summary) — a different, older seating than
  the topic layer's rustgis-geohex L-lattice, and the card labels it as the source's cell so the
  two are never conflated.

## STYLE.md dependency

STYLE.md (SOM-DOC-11159) had **not landed** when this was built. The panels and bars follow the
emerging grammar as briefed — the /media card grammar, the v2/github chip grammar, gold =
active/selected only. When STYLE.md lands, this page is a conformance candidate; two
globe-specific deviations are expected to be judged there: (1) the nav is split top/bottom
because the globe must stay full-screen (the founder's explicit shape for this surface);
(2) the layer toggles live in the bottom bar rather than a side panel, because they are the
globe's primary control and the panels must stay free to close.

## Verification

- `verify-11161.mjs`: **20/20 PASS** on the final bytes — full-screen canvas; panels open by
  default on desktop; collapse → tab; tab restores; dock flips side and writes the URL; SCPM
  toggle writes `layers`; sheet opens/closes (button + Escape); a composed URL reproduces
  panels + layers on a fresh load; phone defaults (both panels to tabs, identity visible,
  bottom bar present); zero page errors. Renders read back at 1600×1000 (default, SCPM-on)
  and 390×844.
- `verify-11161-pick.mjs`: **PASS** — with only base+scpm on, a click at the New York normal
  picked *Verizon Branchburg NEC Datacenter* (40.6, −74.71, cell gh7:-74.4195,40.5435) and the
  card carried its provenance line.
- Two defects found in exercise and fixed before ship: on phone the initial fly-to popped the
  selection sheet over the globe (now: populated, not popped), and the top-bar chips overflowed
  the 390px width (now: scrollable chip row). One browser favicon 404 was silenced with an
  inline icon link; it was the only failed resource.
- Live verification appended below after deploy.

## Live verification (2026-12-08, post-deploy)

- Commit `111a616` pushed to `SoMaCoSF/estate-globe` main (the GitHub-linked deploy route).
- `https://globe.somacosf.com/topics/` — 200, sha256 `9e224c88a60297d0…` **identical to the
  shipped local file** (second poll; the first still served the 11157 bytes during propagation).
- `https://globe.somacosf.com/topics/data/scpm.json` — 200, 1,762,829 B live.
- Neighbours on the wire: `/` sha256 `4dcba9e89dff3916…` and `/v2/` sha256 `5409d9397c5771…` —
  both unchanged; `/github/` 200. Augment-only holds live.
- The live page itself was not screenshot from this VM (the standing proxy-tunnel seam);
  the render grade rests on sha-identical bytes plus the local renders read back above.

```mermaid
flowchart LR
  SM["SCPM supply-map build<br/>SOM-DOC-10778 · elements.geojson"] -->|build_scpm.py<br/>asserts counts vs SUMMARY| SJ["topics/data/scpm.json<br/>18,257 points + provenance"]
  SJ --> L6["DC/SCPM stratum<br/>4 Points clouds, pickable"]
  subgraph VIEW["/topics/ — full-screen globe"]
    TB["TOP BAR<br/>identity + view switch"] --- G["GLOBE<br/>base · nodes · geohex · topics · cables"]
    G --- BB["BOTTOM BAR<br/>layers · reading · shell readout"]
    PL["CONTROLS panel"] -. floats .-> G
    PR["SELECTION panel"] -. floats .-> G
    L6 --> G
  end
  URL["URL state<br/>layers · mode · city/topic · panels"] --- VIEW
```
