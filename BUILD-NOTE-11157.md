<!--
Ghost Catalog
SOM-DOC-11157-v1.0.0
title: GLOBE TOPIC LAYER — LAYERED GLOBE, RUSTGIS GEOHEX, SEA CABLES, SAYS TOPIC VOXELS
built: 2026-12-08 · founder directive 2026-12-08 09:14 PT; scope expansion 09:15 PT; geocentric correction 09:16 PT; shell-axis extension 09:19 PT
-->

# BUILD NOTE — SOM-DOC-11157 · THE LAYERED GLOBE (TOPIC LAYER)

## TOP HEADER

- **STAMP / VERSION:** SOM-DOC-11157-v1.0.0 · route added: `topics/index.html` (served at
  https://globe.somacosf.com/topics/). V1 (`index.html`) and V2 (`v2/index.html`) files changed: **none**
  (see THE MATH). New crate: `crates/rustgis-geohex` in the rustgis-sprite-stacking workspace
  (that tree is not a git repo on this machine; the tool and its emissions are the record).
- **BUILDER:** Witness crew (subagent), 2026-12-08. Build commands:
  - engine: `cd ~/workspace/rustgis-sprite-stacking && cargo build --release -p rustgis-geohex --offline`
  - emit: `./target/release/rustgis-geohex emit --cities ~/workspace/estate-globe/topics/data-src/cities.json --topics ~/workspace/x-newyorksays/topics.json --out ~/workspace/estate-globe/topics/data --assign-level 6`
    (writes `shells.json`, `grid.json`, `assignments.json` into `topics/data/`)
  - cables: `curl` the two TeleGeography API URLs (below), then `python3 topics/data-src/prep_cables.py`
  - serve: `python3 -m http.server 8791 --bind 127.0.0.1` (in `~/workspace/estate-globe/`)
  - renders: `node ~/workspace/tools/shot/shot.mjs http://127.0.0.1:8791/topics/ <out.png> --width 1600 --height 1100`
    and `--width 390 --height 844 [--full]`
  - ship: `git add topics BUILD-NOTE-11157.md && git commit && git push origin main`
    (Vercel project `estate-globe` `prj_mXC4sY5ubjvagqq6yWlPvPmKnltE` is GitHub-linked to
    `SoMaCoSF/estate-globe`; push to main is the established deploy route, per 11154.)
- **VALIDATOR:** anyone. Validation commands:
  - V1/V2 untouched: `sha256sum index.html v2/index.html` must equal
    `4dcba9e89dff39162fabc1abb72a8c91bdfa010faa49d732e604e9b8b9ecde32` /
    `5409d9397c5771ecce661c2558bc95458268bbe3cc7c0507aea45bec02400903` (pre-build shas, this build).
  - Live: `curl -s -o /dev/null -w "%{http_code}" https://globe.somacosf.com/topics/` → `200`;
    live `/` and `/v2/` sha256 must still equal the two values above.
  - Engine invariants: re-run the emit; `grid.json` must report `cell_count 642, pentagon_count 12`
    at L3 and `assignments.json` `direction_count 40962` at L6.
  - Contract: `assignments.json` `source_fixture` must be `false` and `source_emitted_at`
    must equal the emission's own `emitted_at` in `~/workspace/x-newyorksays/topics.json`.
- **THE MATH:**
  - Goldberg lattice: subdivision frequency ν = 2^L; direction count = 10ν² + 2.
    Grid layer L3: ν = 8 → **642 cells**, of which exactly **12 are pentagons** (the icosahedron's
    own vertices) and 630 hexagons — the tool counts both, the page prints both.
    Seating layer L6: ν = 64 → **40,962 directions**; cell grain ≈ 100 km at the surface.
  - Cell identity = (direction from geocenter, shell). Position = where the normal pierces its
    shell. (q, r) = face-local axial coordinates (mapping documented below).
  - Seating: 35 emitted topics → 35 distinct L6 cells claimed, nearest-unclaimed to the New York
    anchor (40.7128, −74.0060), hottest first; cluster spans lat 38.04…43.87, lon −78.35…−69.91.
  - Voxel display: prism height h = 0.05 + 0.55·heat (globe units, R = 3); radius from the
    emitted cell corners × 1.3 × 0.5. Height is a display scale reaching into shell +1
    (Troposphere, 0–12 km) — stated on the page; it is not a measured altitude.
  - Cables: 734 cable systems, 1,930 landing points after rounding coordinates to 2dp
    (source file: 712 cable features at fetch time per TeleGeography's own count in third-party
    snapshots; the live API returned 734 features on 2026-12-08 — the fetched bytes govern).
  - Shell table: 17 records, indices −5…+11, every record {index, name, lower_km, upper_km, source}.

## The phased scope (as expanded by the founder, 2026-12-08)

**Phase A — layer architecture.** The new view is a layer system, not a single scene: five
independently toggleable strata over one globe (base geography / estate nodes / geohex grid /
topic voxels / sea cables), each a separate THREE group, layer + mode + selection state carried
in the URL (`?layers=…&mode=city&city=newyork`, `?mode=topic&topic=<id>`) so any view is
shareable. The switcher gains a third chip; V1 and V2 do not link back (their bytes are frozen),
so the new view is reached from the globe root only by URL — stated here, not hidden.

**Phase B — rustgis geohex (basis corrected by the founder, 09:16 PT).** The anchor is NOT a
surface point and the earlier SF candidate anchor (37.785, −122.4, NOT_RATIFIED) plays no part
in this derivation. The founder's construction, implemented as written: the anchor is Earth's
center, (0,0,0) in the Earth-centered frame; every cell is the centerpoint of the normal for its
vector from (0,0,0); cells sit in shells of a volumetric point cloud; anchoring is deterministic
because it derives from Earth-center normals alone. The tool is a new crate in the RustGIS
family — `rustgis-geohex`, added to the rustgis-sprite-stacking workspace beside rustgis-sprite
(hexlab-rust was surveyed: it is a flat city-CAD axial kit, not a spherical geohex engine, so
the grammar tool stands as its own crate in the GIS line rather than borrowing hexlab's name).
The web page performs **no tiling math**: lattice, corners, and seating are computed by the tool
and consumed as data.

The (q, r) mapping, as implemented: the direction set is the vertex set of a subdivided
icosahedron. Each vertex is born on one of the 20 icosa faces with barycentric lattice
coordinates (i, j), i,j ≥ 0, i+j ≤ ν; its face-local axial address is (face, q = i, r = j) in
that face's frame (q along edge A→B, r along A→C). A vertex shared by several faces keeps the
**lowest face index** — the seam rule, deterministic. Cell corners are the centroids of the
triangles incident to the vertex, ordered angularly around its normal. Icosahedron orientation:
the classic (±1,±t,0), (0,±1,±t), (±t,0,±1) vertex set in ECEF axes, t = (1+√5)/2 — a stated
derivation choice. Pins carried in every emitted file's meta block and printed on the page:
frame = WGS84 ECEF (PIN, awaiting founder confirmation); normal = geocentric direction (PIN);
base-size/subdivision level (PIN — the levels used, L3 grid / L6 seating, are stated per file).
`anchor_grade: FOUNDER-STATED-GEOCENTRIC`. Canonical cells minted: **0**.

**The shell axis (founder extension, 09:19 PT).** Shell 0 IS Earth's surface — the WGS84
ellipsoid; terrain is data, not datum. The tool emits the absorbed shell table
(`topics/data/shells.json`): USGS structure below (crust −70…0, upper mantle, lower mantle,
outer core, inner core to −6,371), NOAA/NASA atmosphere above (troposphere 0–12, stratosphere
12–50, mesosphere 50–85, thermosphere 85–600, exosphere 600–10,000), the FAI Kármán line as a
boundary marker at 100, NASA/IADC orbital regimes (LEO 160–2,000, MEO 2,000–35,786), the ITU
GEO arc marker at 35,786. Bands may overlap (LEO overlaps the atmosphere bands); the index
orders surface-outward. Two rows are ESTATE EXTENSION (cislunar I/II) under the stated rule —
beyond the GEO arc, successive shells double in width from a 10,000 km first step — flagged in
their source fields, never dressed as agency definition. The page's layer UI labels the grid
and voxels by shell 0's absorbed name and prints the whole table below the fold.

**Phase C — sea cables.** TeleGeography Submarine Cable Map, fetched live 2026-12-08 from the
project's own public API (`submarinecablemap.com/api/v3/cable/cable-geo.json`,
`…/landing-point/landing-point-geo.json`). License verified at the source repository
(telegeography/www.submarinecablemap.com): **CC BY-NC-SA 3.0** — attribution
"© TeleGeography — submarinecablemap.com" rides the view, the legend, and the data file's own
provenance block; NonCommercial + ShareAlike terms are named on the page. Coordinates rounded
to 2dp as the ShareAlike adaptation. No invented routes: every drawn segment is a fetched
segment. Technique survey for the whole view (harvest, credited): one InstancedMesh with
per-instance color and instanceId picking (VoxForge, makinchii.dev — 16,384 voxels at 8 draw
calls, picks verified identical across render paths); the thunderclawai hex-grid plan
(InstancedMesh + instanceId→hex-key map + DPR cap 2); V1's own dotted-earth/atmosphere grammar
for the base layer.

**Phase D — topic voxels on the rustgis grid.** The real emission landed during this build, so
the view ships the real signal, not the fixture: `~/workspace/x-newyorksays/topics.json`
(SOM-DOC-11156, `somaco.signal-voxels/1`, emitted 2026-12-08T17:20:01Z) — 35 New York topics
with gloss, heat + heat basis, place, source URL, and a 40-edge topic-link graph. The contract
as consumed: the tool reads the emission's `topics[]` (heat_basis accepted as heat_method) and
re-seats every topic on Phase B cells; the emission's own surface-local (q, r) is NOT used for
globe placement (its `normal`/`lat`/`lon` ride the record as card data). One seating rule was
changed on measurement: seating each topic at its own place scattered the field across the
region (every place in one city shares the city's few nearest lattice directions, so later
topics spilled degrees away) — topics therefore cluster on the **city's** normal, nearest
unclaimed directions, hottest first. BY CITY mode: New York shows its 35; the other nine Says
cities are named in the picker as not-yet-emitting and draw nothing. BY TOPIC mode: the chosen
topic goes gold, its linked topics in the same emission light, the rest dim, and the panel
names the cities still to emit — the thread's shape without extrapolated data.

## Verification (2026-12-08, this build)

- Engine: cargo build clean (1 dead-code warning); emit reports shells 17 (−5…+11),
  grid 642 cells / 12 pentagons, seating 40,962 directions / 35 assigned, `source_fixture: false`.
- Renders read back from the exact shipped bytes (local serve): desktop 1600×1100 — globe
  facing New York, 35 distinct prisms, gold ring on the selected (hottest) voxel, grid, nodes,
  cables (when enabled), card with heat basis, place, and cell address face 10 · q 1 · r 42 · L6;
  phone 390×844 full page — stacked layout, chips, canvas, card, index table, and shell table
  all legible. Live-URL screenshots from this VM remain blocked by its proxy tunnel
  (ERR_TUNNEL_CONNECTION_FAILED, per 11150/11152/11154); the live claim below is graded on
  sha-identical bytes + these local renders, and says so.
- (Live verification block appended after deploy, below.)

## Seams, on the face

- One city emits. Multi-city anything would be invention; the view names the nine absences.
- L6 grain ≈ 100 km: a voxel's cell is the lattice cell the city's normal claims, not a survey
  of the topic's place (the place is printed on the card as the emission's data).
- Heat is the emitter's graded reading (recency, outlet count, mass signals — its stated
  method), not a measured platform metric; the basis rides every card.
- The pins (frame, normal, level) are the founder's to confirm; until then every emission and
  the page itself carry FOUNDER-STATED-GEOCENTRIC with the pin status printed.
- V1/V2 carry no link to /topics/ (their bytes are frozen by the augment-only fence); the
  topic layer is reachable by URL and from this note.

## Live verification (post-deploy, 2026-12-08)

- Deploy commit `90c7155` pushed to `SoMaCoSF/estate-globe` main (GitHub-linked Vercel route).
- `https://globe.somacosf.com/topics/` → **200**, sha256 `47b3929fb086d744…` == local
  `topics/index.html` at the shipped commit.
- `https://globe.somacosf.com/topics/data/assignments.json` → **200**, sha256
  `20acd2431e737f13…` == local file.
- V1 live `/` sha256 `4dcba9e89dff3916…` and V2 live `/v2/` sha256 `5409d9397c5771ec…` —
  both identical to their pre-build values. Augment-only holds on the wire, not just on disk.
- Render grade: local renders on sha-identical bytes (desktop + phone, read back above);
  the live page itself was not screenshot from this VM (proxy tunnel), per the standing seam.
