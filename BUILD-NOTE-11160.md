<!--
Ghost Catalog
SOM-DOC-11160-v1.0.0
title: GITHUB GLOBE — THE SOMACOSF GITHUB ACCOUNT AS A GLOBE VIEW
built: 2026-12-08 · founder directive 2026-12-08 09:27 PT
-->

# BUILD NOTE — SOM-DOC-11160 · THE GITHUB GLOBE

## TOP HEADER

- **STAMP / VERSION:** SOM-DOC-11160-v1.0.0 · route added: `github/index.html` (served at
  https://globe.somacosf.com/github/). V1 (`index.html`), V2 (`v2/index.html`) and the topic
  layer (`topics/index.html`) files changed: **none** (see THE MATH).
- **BUILDER:** Witness crew (subagent), 2026-12-08. Build commands:
  - census: `cd ~/workspace/estate-globe/github && python3 build_census.py`
    (fetches via `gh api user/repos`, authenticated as SoMaCoSF; writes `repos.json` +
    `census.json`; asserts the public count against `gh api user` `public_repos`)
  - serve: `python3 -m http.server 8931` (in `~/workspace/estate-globe/`)
  - renders: `node ~/workspace/tools/shot/shot.mjs http://127.0.0.1:8931/github/ <out.png>
    --width 1600 --height 1000` and `--width 390 --height 844`, plus `?cat=fleet`
  - ship: `git add github BUILD-NOTE-11160.md && git commit && git push origin main`
    (Vercel project `estate-globe` is GitHub-linked to `SoMaCoSF/estate-globe`; push to main
    is the established deploy route, per 11154/11157.)
- **VALIDATOR:** anyone. Validation commands:
  - Prior views untouched: `sha256sum index.html v2/index.html topics/index.html` must equal
    `4dcba9e89dff39162fabc1abb72a8c91bdfa010faa49d732e604e9b8b9ecde32` /
    `5409d9397c5771ecce661c2558bc95458268bbe3cc7c0507aea45bec02400903` /
    `47b3929fb086d744e719c4a27bcd61521f23ec4cdf2e3e7474ac093fa19ee14e` (pre-build shas).
  - Census reconciles: `jq length github/repos.json` = 229 and `jq .public_repos
    github/census.json` = 229 = `gh api user --jq .public_repos`.
  - No private names in the tree: `grep -c private github/repos.json` finds only the
    schema-free public records (repos.json carries no `private` field at all); private repos
    exist in the build only as the count in `census.json`.
  - Spot-check any card against `gh api repos/SoMaCoSF/<name>` — fields must match exactly.
- **THE MATH:** census totals are the API's own: `user/repos` returned **349** records;
  **229 public** (== `gh api user` `public_repos`, asserted in the builder) + **120 private**
  (349 − 229, counted, never named). Category counts sum to the public total:
  fleet 16 + substrate 10 + says 0 + product 26 + data 10 + archive 142 + unplaced 25 = **229**.
  Augment-only: the three pre-existing view files' sha256 are identical before and after
  (above); this build adds exactly one route and two data files.

## Census

- Method: `gh api --paginate user/repos?per_page=100` (authenticated as SoMaCoSF), fields
  name / description / language / topics / updated_at / stars / fork / archived / visibility /
  url. Fetched 2026-12-08T17:29:47Z; the fetch timestamp rides in `census.json` and on the page.
- Account shape at census: 67 public repos are the account's own, 162 are public forks;
  228 of 229 public repos carry **no topics**, 26 carry no description, 171 have no primary
  language. Fields the API doesn't return stay empty on the cards — a missing description
  prints "No description on GitHub.", never a paraphrase.
- **Private boundary:** `repos.json` contains public repos only. Private repos were counted
  from the same authenticated listing (120) and their names/descriptions were never written
  to any file in this tree. The count itself prints on the page, per the brief.

## Category mapping rule

Ordered, first match wins, over (name, description, language, fork); the rule id that placed
each repo is stored on its record in `repos.json`, so every placement is auditable:

- **R1 fleet** — name contains `omarchy` (or is `somacomarchy-plugins`) → FLEET · PLUGINS
- **R2 says** — name carries a `says` segment → SAYS · GEOGRAPHY (0 public repos match today;
  the region renders and says so)
- **R3 substrate** — name/description hits substrate keywords (uuid, imbuu, gyst,
  ghost-catalog, spoctalk, substrate, self-decoding, cryptograph, post-quantum, ml-dsa,
  ml-kem, "identity is infrastructure") → SUBSTRATE · CRYPTO
- **R4 product** — surface keywords (game, platform, configurator, reader, globe, dossier,
  explainer, sandbox, web app, status board, hosting, front end) → PRODUCT · SURFACES
- **R5 data** — analysis keywords (analysis, earthquake, tectonic, oligarch, tracker,
  scraper, intelligence, census, telemetry, audit log) → DATA · INTELLIGENCE
- **R6 archive** — `fork == true` and nothing above matched → ARCHIVE · FORKS (the shelf is
  placed by the fork flag, stated on the region, not disguised as a content judgment)
- **R7 unplaced** — no rule matched → UNPLACED, labeled as such on the page

Regions wear the v2 die grammar's roles: COMPUTE / IDENTITY DIE / EDGE I/O / CENSUS /
SURFACES / COLD STORAGE / NO RULE MATCHED.

## The view

- `github/index.html` — one self-contained page in the globe family grammar (v2 palette,
  mono stack, view-switch chips now four: V1 / V2 / TOPICS / GITHUB). Data loads from
  root-absolute `/github/repos.json` + `/github/census.json`, so `/github` and `/github/`
  resolve identically (the 11153 relative-path lesson).
- Primary interaction is **category filtering**: chips carry counts; gold marks the active
  filter only; a search box filters name+description; filter + search state rides in the URL
  (`?cat=fleet&q=…`) so a filtered view is a link.
- Each card: repo name (link to the repo), FORK/ARCHIVED badges from the API flags, the real
  GitHub description or the no-description line, language · stars · updated date.

## Style dependency

STYLE.md (SOM-DOC-11159) had **not landed** when this was built. The page follows the
emerging pattern as briefed — filter chips with counts, gold = active only, the /media + v2
grammar — and states the dependency in its footer. When STYLE.md lands, this page is a
conformance candidate, not a conformance claim.

## Verification

- Census count reconciles with the API total (229 public asserted in the builder; 349 total).
- Spot check: `estate-globe`, `omarchy-remove-your-data`, `mcp-everything` re-read from the
  API after the build — every field matches `repos.json` exactly.
- Renders read back from the shipped bytes over local HTTP: desktop 1600 (all regions, chips,
  census line legible), phone 390 (single column, chips wrap, search full width), and
  `?cat=fleet` (FLEET chip gold, other regions hidden, URL state correct).
- Live verification appended below after deploy.

## Live verification (post-deploy, 2026-12-08)

- Deploy commit `3d7616c` pushed to `SoMaCoSF/estate-globe` main (GitHub-linked Vercel route).
- `https://globe.somacosf.com/github/` → **200**, sha256 `18293c66a4b5f3cd0ad…` == local
  `github/index.html` at the shipped commit. Live `github/repos.json` parses at **229 repos**.
- Augment-only on the wire: live `/`, `/v2/`, `/topics/` sha256 are
  `4dcba9e8…` / `5409d939…` / `47b3929f…` — identical to the pre-build baselines above.
- Live render was not screenshotted from this VM (proxy tunnel — the standing seam);
  the render grade rests on the local-HTTP renders of the sha-identical shipped bytes,
  read back at 1600px, 390px, and `?cat=fleet` before deploy.

```mermaid
flowchart LR
  GH[GitHub API<br/>user/repos, authenticated] -->|349 records| BC[build_census.py<br/>ordered rules R1–R7]
  BC -->|229 public only| RJ[repos.json]
  BC -->|totals + 120 private counted| CJ[census.json]
  RJ --> VIEW[/github/ view<br/>filter chips + search]
  CJ --> VIEW
  VIEW -.->|augment-only, shas frozen| G[globe.somacosf.com<br/>V1 · V2 · TOPICS · GITHUB]
```
