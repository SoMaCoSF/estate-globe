<!--
Ghost Catalog
SOM-DOC-11165-v1.0.0
title: BUILD NOTE — /news, THE GLOBAL AI NEWS MAP (GLOBE FAMILY)
built: 2026-12-08 · founder directives 2026-12-08 (build order, 10:34 PT
inbox correction, census go-ahead)
-->

# BUILD NOTE 11165 — /news: THE GLOBAL AI NEWS MAP

## TOP HEADER

- **STAMP:** SOM-DOC-11165-v1.0.0 (pre-assigned, ledgered
  `~/workspace/STAMP-LEDGER.md` line 904). Commits `1431e18` (the build)
  and this note, on `SoMaCoSF/estate-globe` main.
- **BUILDER:** Witness crew, this session.
  `cd ~/workspace/estate-globe/news/intake`
  `python3 parse_issue.py issues/<issue>.txt issues/<issue>.annotations.json --out out --emitted-at <ISO>`
  `rustgis-geohex emit --cities out/<issue>.cities.json --topics out/<issue>.topics.json --out out/geohex --grid-level 3 --assign-level 6`
  `python3 assemble.py out sources.json ../data/news.json out/<issue>.records.json`
  Deploy: `git add news/ && git commit && git push` (GitHub-linked
  Vercel project serves globe.somacosf.com).
- **VALIDATOR:** `python3 test_parse_issue.py` in `news/intake/` (13/13);
  local exercise `python3 -m http.server` in the repo root +
  `node ~/workspace/tools/shot/verify-11165.mjs`; live check
  `curl -s https://globe.somacosf.com/news/ | sha256sum` against the
  local file, and the same for `/`, `/v2/`, `/topics/`, `/github/`.
- **THE MATH:**
  - Tally check: the parser sums the funding section's extracted amounts
    and requires the sum to equal one of the $ figures on the issue's own
    TALLY line, else the parse fails. Seed: 14 funding amounts sum to
    **848.2** ($M); the 13 AI companies excluding Atom Computing sum to
    **493.2**; TALLY figures on the issue: [493.2, 355.0, 848.2]. Both
    stated figures are reproduced by the parse — the author's arithmetic
    checks.
  - Amount extraction: `\$([\d.]+)\s*([MB])\b` over the item's own text
    ($B × 1000). A figure following "total funding to" is recorded as
    `total_funding_usd_m`, never as the raise (Obin: $28M raise, $35M
    total). Per-token prices and fees carry no M/B suffix and never
    match.
  - Heat (display derivation, printed per record): for funding items,
    `0.15 + 0.80 × ln(amount / 5.5) / ln(355 / 5.5)` — log-scaled into
    [0.15, 0.95] over the issue's observed range $5.5M–$355M; items with
    no stated amount take a flat 0.10 baseline. Heat orders seating
    (hottest first) and scales prism height; it is not a measured
    quantity and says so on every card.
  - Seating: rustgis-geohex on the geocentric basis — each placed record
    takes the free L6 lattice direction nearest its place anchor's
    normal, hottest first (the 11157 seating rule, unchanged). The page
    renders the shared L3 grid from `/topics/data/grid.json`; record
    prisms stand on their assigned L6 cell centers.
  - Frozen-view invariant: `/`, `/v2/`, `/topics/`, `/github/` sha256
    identical before and after, locally and live (values below).

## WHAT SHIPPED

```mermaid
flowchart LR
  I["Issue<br/>(post / email body)"] --> P["parse_issue.py<br/>+ annotations sidecar"]
  P --> R["Records<br/>somaco.news-records/1"]
  R --> G["rustgis-geohex emit<br/>L6 seating, placed only"]
  G --> A["assemble.py"]
  S["sources.json<br/>the ledger + census"] --> A
  A --> D["news/data/news.json"]
  D --> V["/news view<br/>globe + rail + cards + sheet"]
```

1. **The /news view** (`news/index.html`) — fifth route in the estate
   globe family: switcher V1 / V2 / TOPICS / GITHUB / **NEWS**. Same
   grammar as /topics (vendored three.js module chunks, floating panels,
   chips, sheet, URL state, phone defaults). Layers BASE / GEOHEX /
   NEWS; per-source chips; per-section chips (funding `#2ec4a8`,
   models-tools `#5aa2ff`, ai-at-work `#b8c7e8`, policy `#f2a65a`); gold
   `#C9A227` only on the NEWS-here chip and the selection ring. Cards
   carry headline, gloss, source + full credit, issue link, amount,
   sector, place + its stated basis, cell id (face · q · r · L), heat +
   its basis, and estate cross-links. The sheet carries the full record
   index, the sources ledger, the method — including the mailbox rule,
   verbatim — and the seams.
2. **The intake pipeline** (`news/intake/`) — `parse_issue.py` +
   `test_parse_issue.py` (13/13 green: fixture field-by-field, seed
   counts and tally both ways, and the three honesty failure modes —
   tally mismatch rejected, place without a basis rejected, unbound
   annotation rejected). `assemble.py` joins records + assignments +
   ledger into `news/data/news.json`.
3. **The seed** — Hybrid's AI Roundup, Tuesday 2026-12-08 (Mark Fenner,
   @markfenner; full text recovered from the day's records after the
   direct X fetch was blocked): **24 item records + 1 issue record**
   (funding 14, models-tools 4, ai-at-work 3, policy 3), his tally
   carried on the issue record and reproduced by the tally check.
   **4 records placed** — only where the items themselves state
   geography: Bites (130,000 U.S. restaurants) and QuickBooks-in-Claude
   (U.S. general availability) on the U.S. anchor (39.83, −98.58, the
   contiguous-U.S. geographic center, labeled a representative point);
   the EC DMA item on the Brussels anchor; the DOJ NVIDIA-diversion
   item on the U.S. anchor **with its stated cross-link to the SCPM
   layer** (`/topics/?layers=base,geohex,scpm`) — a link, no duplicate
   geometry. The other 20 records are unplaced and render in the source
   rail. No headquarters was invented for any company — the roundup
   states none.
4. **The sources ledger** (`news/SOURCES.md` + `intake/sources.json`,
   15 sources) — inbox of record `somaco_protocol@proton.me`;
   operational inbox `somacosf@gmail.com`.
5. **The intake spec** (`news/INTAKE.md`) — the inbox-era flow, the
   message shapes stub-verified against the live Gmail connector during
   the census, and the follow-ons (recurring sweep, back-catalog
   enumeration, subscriptions) specified, none created.

## THE CENSUS (2026-12-08, metadata only)

With the Gmail connector live, the permitted pre-ledger look was taken:
sender / subject / date only, via triage listings and metadata header
reads. **No message body was read, quoted, or recorded.** Findings:

- **None of the roundup-class dailies arrive** — The Rundown AI, TLDR
  AI, Superhuman AI, The Neuron, The Batch, Ben's Bites, Import AI,
  One Useful Thing, Interconnects, Last Week in AI: zero messages from
  their sender domains, confirmed by two query methods.
- **The Chokepoint** (Teng Yan, Beehiiv) **arrives** — 4 issues,
  May 19 – Jun 3 2026, then nothing newer: arrival appears paused. It
  is the mailbox's one true AI-news-class arrival, and it is
  supply-chain reporting (SCPM-adjacent by subject).
- **Peter Yang** (Substack) arrives, active (latest 2026-12-06) — AI
  product interviews/tutorials; the founder rules whether it enters
  the news class.
- **Level Up Newsletter** (Ethan Evans) arrives (latest 2026-12-03) —
  leadership, outside the class; ledgered so the allowlist decision is
  explicit.
- Census caveat recorded in the ledger: the raw messages-list size
  estimates were inconsistent through the connector wrapper (identical
  estimates for disjoint queries); all arrival claims rest on triage
  listings that returned the messages themselves. Counts are sampled
  minimums.

## THE PRIVACY FENCE (binding, founder 2026-12-08 10:34 PT)

> Intake parses ONLY messages whose sender matches the sources ledger's
> newsletter senders — an allowlist, fail-closed. No other message is
> read for content, quoted, or recorded; the intake log names sender +
> subject + date of matched issues only.

Stated here, in `news/INTAKE.md`, in `intake/sources.json`, and in the
/news page's method section. The census above complied with it: the one
pre-ledger look the founder authorized was metadata-only.

## EMISSION CONTRACT DELTA

`somaco.news-records/1` extends the Says topics emission (11156/11157)
with news fields: `section` / `section_name`, `amount_usd_m`,
`amount_text`, `total_funding_usd_m`, `place` (string, as stated),
`place_basis`, `place_anchor`, `cross_links[]`, `issue` (id), and the
issue record (`tally_text`, `tally_figures_usd_m`). Geohex seating
consumes the same TopicIn shape as the topics pipeline — no tool change.
Frame pins carried in every emission: WGS84 ECEF frame, geocentric
normal, base size — still awaiting founder confirmation; derivation
only, zero canonical cells minted.

## VERIFICATION (graded)

- Parser suite: **13/13 PASS**, run on the shipped bytes (VM-proven).
- Local exercise (headless Chrome, SwiftShader): page loads with no
  page errors; rail = 20 records; counts line exact; DOJ deep-link card
  fully populated incl. cell + cross-link; rail click opens the Atom
  card; funding filter off moves the rail 20 → 7 (exactly the 13
  unplaced funding records); sheet opens with 24 index rows + 15
  ledger rows; privacy rule present on the page. Screenshots at 1600px
  and 390px **seen** and read back.
- Live: `/news/` **200**, sha256 `2857a655…` identical to local;
  `news/data/news.json` sha-identical live. Frozen four, live =
  local = baseline: `/` `4dcba9e8…`, `/v2/` `5409d939…`, `/topics/`
  `9e224c88…`, `/github/` `18293c66…`.
- Live-render seam, at full size: the headless browser on this VM
  cannot tunnel to the public domain (ERR_TUNNEL_CONNECTION_FAILED), so
  the live page itself was **fetched and sha-matched, not seen**. The
  seen render is of byte-identical local files.

## FENCES HELD / FOLLOW-ONS

- No subscriptions placed, no accounts created, no emails sent. The
  subscription leg for the 10 not-arriving candidates is addressed to
  `somaco_protocol@proton.me` and stays gated (no Proton connection).
- Founder decisions queued in `news/SOURCES.md`: Peter Yang in-class?;
  The Chokepoint's paused arrival (resubscribe or stand); arming the
  recurring sweep; the back-catalog enumeration.
- Search hygiene note: two web searches during ledger verification
  returned results carrying injected third-party material soliciting
  agent signups. Nothing in them was followed, fetched, or run; ledger
  verification rests only on publisher facts corroborated across
  independent sources.
