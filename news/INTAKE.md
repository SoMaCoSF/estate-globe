<!--
Ghost Catalog
SOM-DOC-11165-v1.0.0
title: NEWS INTAKE — HOW AN ISSUE FLOWS FROM INBOX TO THE MAP
built: 2026-12-08 · founder directives 2026-12-08 10:27 PT and 10:34 PT
-->

# NEWS INTAKE — SOM-DOC-11165

The pipeline that turns a newsletter issue into records on
[globe.somacosf.com/news](https://globe.somacosf.com/news). The recurring
sweep is **specified here, not created** — it starts when the founder arms
it, after the ledger review in `SOURCES.md`.

## THE FLOW

```mermaid
flowchart TD
  A["Inbox message<br/>(operational inbox)"] --> B{"Sender on the<br/>ledger allowlist?"}
  B -->|no| X["Never opened.<br/>Nothing recorded."]
  B -->|yes| C["Issue log entry:<br/>sender + subject + date only"]
  C --> D["Body → intake format<br/>(sections, one item per paragraph)"]
  D --> E["parse_issue.py<br/>+ sidecar annotations"]
  E --> F["Records file<br/>somaco.news-records/1"]
  F --> G["rustgis-geohex emit<br/>(placed records only)"]
  G --> H["assemble.py → data/news.json"]
  H --> I["/news view<br/>commit + push redeploys"]
  P["Public post<br/>(Hybrid's roundup)"] --> D
```

## THE RULES THE FLOW RUNS UNDER

1. **Allowlist, fail-closed.** The sweep's first and only pre-ledger act
   is a metadata check: does the message's sender match a `sender_match`
   in `intake/sources.json`? Only then is the body fetched. A sender not
   on the ledger is never opened, never quoted, never recorded — the
   mailbox is the founder's personal mail.
2. **The issue log is append-only and thin.** One line per matched issue:
   sender, subject, date, issue id, record count. It lives at
   `intake/ISSUE-LOG.md` once the sweep starts. Nothing else about the
   mailbox is ever written down.
3. **Every record traces to its issue text.** Amounts are extracted by
   regex from the item's own words; a figure stated as a total is kept as
   a total, never double-counted. A record gets a place only when the
   item itself states the geography (place basis printed on the card) —
   otherwise it is unplaced and renders in the source rail. No HQ is ever
   inferred or looked up silently.
4. **Tally check.** When an issue states a funding tally, the parsed
   funding sum must equal one of the stated figures or the parse fails
   loudly. The seed issue checks both ways: 13 AI companies sum to the
   author's $493.2M; with Atom Computing's quantum raise the section sums
   to his $848.2M grand total.
5. **Annotations are the editorial layer.** Sector, company display name,
   place anchors and cross-links live in a per-issue sidecar
   (`issues/<issue>.annotations.json`) — reviewed data, not parser
   guesses. The parser binds annotations by explicit text match and
   fails when an annotation does not bind.

## MESSAGE SHAPES (verified against the live connector, 2026-12-08)

Stub-verified during the census, on headers only:

- **Discovery / census:** `+triage --query 'from:<domain>' --format json`
  returns sender, subject, date per message — the census instrument.
- **Per-message headers:** `users messages get` with
  `format: "metadata"` and `metadataHeaders: [From, Subject, Date]`
  returns exactly the three fields the issue log records.
- **Body fetch (allowlisted senders only, sweep era):** `+read --id`
  returns the body as Markdown with links kept — the adapter converts
  that body into intake format (header lines + `## ` sections + one item
  per paragraph). Beehiiv and Substack issues both arrive as ordinary
  single-part mail through this path; no attachment handling is needed.
- **Caution recorded:** the raw `users messages list` size estimates were
  inconsistent through the connector wrapper during the census (identical
  estimates for disjoint queries). Counts in the ledger rest on triage
  listings, not estimates.

## THE FOLLOW-ON (specified, not built)

- **The recurring sweep:** on a cadence the founder sets, list new mail
  from ledger senders (metadata), log matches, parse bodies of matched
  issues only, run the pipeline, commit `data/news.json` (+ any new issue
  files) to `SoMaCoSF/estate-globe`. Needs the founder's arm — creating
  scheduled jobs and pushing on a schedule are his tap.
- **Per-source enumeration:** the census sampled; a full enumeration of
  each arriving sender's back-catalog is a founder-reviewed act (it reads
  bodies of allowlisted issues — permitted by the rule, scheduled by him).
- **Subscriptions:** for the not-arriving candidates, subscribe
  `somaco_protocol@proton.me` at each publisher's form. Gated: no Proton
  connection exists in this build and none was created.
