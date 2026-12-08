<!--
Ghost Catalog
SOM-DOC-11154-v1.0.0
title: GLOBE V2 — SCHEMATIC (DIE FLOORPLAN) ALTERNATE VIEW, AUGMENT-ONLY BESIDE V1
built: 2026-12-08 · founder directive 2026-12-08 09:02 PT, steering 09:07 PT
-->

# BUILD NOTE — SOM-DOC-11154 · GLOBE V2 SCHEMATIC VIEW

## TOP HEADER

- **STAMP / VERSION:** SOM-DOC-11154-v1.0.0 · route added: `v2/index.html` (served at
  https://globe.somacosf.com/v2/). V1 files changed: **none** (see THE MATH).
- **BUILDER:** Witness crew (subagent), 2026-12-08. Build commands:
  - `python3 -m http.server 8791 --bind 127.0.0.1` (serve `~/workspace/estate-globe/`)
  - `node ~/workspace/tools/shot/shot.mjs http://127.0.0.1:8791/v2/ <out.png> --width 1600 --height 1100 --full`
  - `node ~/workspace/tools/shot/shot.mjs http://127.0.0.1:8791/v2/ <out.png> --width 390 --height 844 --full`
  - ship: `git add v2/index.html BUILD-NOTE-11154.md && git commit && git push origin main`
    (Vercel project `estate-globe` `prj_mXC4sY5ubjvagqq6yWlPvPmKnltE` is GitHub-linked;
    push to `SoMaCoSF/estate-globe` main is the established deploy route.)
- **VALIDATOR:** anyone. Validation commands:
  - V1 untouched: `curl -s https://globe.somacosf.com/ | sha256sum` must equal
    `4dcba9e89dff39162fabc1abb72a8c91bdfa010faa49d732e604e9b8b9ecde32` (pre-build live sha,
    also the sha of local `index.html` before this build).
  - V2 live: `curl -s -o /dev/null -w "%{http_code}" https://globe.somacosf.com/v2/` → `200`;
    `curl -s https://globe.somacosf.com/v2/ | sha256sum` must equal the sha of local
    `v2/index.html` at the shipped commit.
  - Data identity: `sha256sum assets/nodes.js` local == live `https://globe.somacosf.com/assets/nodes.js`
    (`7dafee1b269d3b7deb20ea2dbbb38e42c3ce3a19b75059961c9816c49ac8a7d7` at build time) —
    V2 loads `../assets/nodes.js`, the same file V1 reads; no second probe exists.
  - Links: every node URL in `assets/nodes.js` fetched once (see Verification).
- **THE MATH:**
  - Node conservation: 46 nodes in `ESTATE_DATA.nodes` = FLEET 6 + IDENTITY 6 + SAYS 14 +
    DATA 9 + PQ 2 + PRODUCT 9 = **46**. No node added, dropped, or renamed; placement map is
    in the page source (`MAP`, label → region), defaulting to PRODUCT for any unmapped label.
  - Probe header carried verbatim from the same record: 85 sites probed at
    2026-12-07T04:35:21Z, 85 reachable, 0 unreachable (probe metric: one GET per site,
    rate = bytes / total fetch ms — V1's definition, not recomputed here).
  - Down rule (printed in the on-page legend): a node shows DOWN iff `probeOk == false`
    or `probeStatus >= 400` in that record. At the probe of record that is 4 of 46 nodes
    (mission-control-hub 404, muse-identity 404, Slack 403, spoc 503); the other 42 show LIVE.
  - Gold discipline: `#C9A227` appears only on the hub (the root), the selected node,
    the current-view switch chip, and the source-surface link — live/selected semantics only.

## What V2 is

A GPU-die floorplan of the same estate V1 draws as a planet. One substrate (captioned
"SUBSTRATE — THE SOMACO UUID PROTOCOL"), one hub block (ESTATE ROOT), and six region blocks
with die roles: FLEET · OMARCHY (COMPUTE), IDENTITY · COMMS (STORE · FABRIC),
SAYS · GEOGRAPHY (EDGE I/O — the public doors), DATA · INTELLIGENCE (STORE · CENSUS),
PQ · CRYPTO (CRYPTO UNIT), PRODUCT · SURFACES (EDGE I/O). Each block is labeled with its
name, its die role, its node count and up-count from the probe, and a two-line gloss.
Traces are registry parent links only: the hub bus (every node's parent chain roots at the
estate root) plus one named uplink, hub → SPOC, because every Says node's registry parent
is the says-network. A legend sits on the view. Clicking a node chip opens its dossier
(what/why from the registry), its probe line (status, ms, KB, KB/s, grade, mint), and a
link to its source surface; a full index table below the die lists all 46 nodes with the
same links. The view switch at the top returns to V1 in one click; V2 never replaces V1.

## Verification (2026-12-08, this build)

- Local renders read back at 1600px and 390px (`shot.mjs`): desktop — all six regions,
  legend, hub, traces, detail panel, and index legible; phone — page stacks, the die
  scrolls horizontally at a legible min-width (800px), index and detail fully readable.
- Link check, all 46 unique node URLs fetched once: **42 × 200**; the 4 non-200s agree
  exactly with the probe of record (github.com/SoMaCoSF/muse-identity 404,
  github.com/SoMaCoSF/mission_control 404 — private repos to an anonymous fetch;
  somacoprotocol.slack.com 403; spoc.somacosf.com 503). Nine URLs that errored under this
  VM's Python TLS were re-checked with curl: all 200.
- V1 byte-identity: pre-build live sha recorded above; post-deploy re-check recorded in
  the ship report for this stamp.
- **Post-deploy (2026-12-08, deployment `dpl_H4QueGhNRaXfd6MWPSnGTDGYd42T`, READY,
  commit `1a75684`):** live `/` sha256 =
  `4dcba9e89dff39162fabc1abb72a8c91bdfa010faa49d732e604e9b8b9ecde32` — **V1 byte-identical
  before and after.** Live `/v2/` → HTTP 200, sha256 =
  `5409d9397c5771ecce661c2558bc95458268bbe3cc7c0507aea45bec02400903` — identical to local
  `v2/index.html`. Live `assets/nodes.js` sha unchanged
  (`7dafee1b269d3b7deb20ea2dbbb38e42c3ce3a19b75059961c9816c49ac8a7d7`).
  Render grade: the live bytes are the exact bytes render-verified locally at 1600px and
  390px; a live-URL screenshot from this VM is blocked by its proxy tunnel
  (`ERR_TUNNEL_CONNECTION_FAILED`, curl unaffected) — the known VM vantage limit, named
  here rather than laundered into a "seen live" claim.

## Seams

- PQ · CRYPTO holds only 2 of the 46 globe nodes (pay, cayman). The estate's PQ stream
  work publishes at cyber.somacosf.com/pq, which is not a globe node; the region gloss
  says so on the page rather than borrowing a node that does not exist in the data.
- Region placement is editorial (from registry titles/dossiers; two nodes, 369 and
  planck, carry no dossier — planck was placed from its own page: "Planck Slate —
  Verified-Count Intelligence" → DATA; 369, "Tesla's 3, 6, 9 · The Gate" → PRODUCT).
- `live` (fleet book) sits in FLEET on the registry's own title, "the fleet book surface,
  kept current as the fleet runs" — listed in the index like every node, given no section,
  no chart, and no trading content of any kind.
- Probe state is the 2026-12-07 record, printed on the view; V2 re-measures nothing.
