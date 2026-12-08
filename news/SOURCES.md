<!--
Ghost Catalog
SOM-DOC-11165-v1.0.0
title: NEWS SOURCES LEDGER — THE GLOBAL AI NEWS MAP'S INTAKE LIST
built: 2026-12-08 · founder directives 2026-12-08 10:27 PT and 10:34 PT
-->

# NEWS SOURCES LEDGER — SOM-DOC-11165

The machine-readable twin of this file is `intake/sources.json`; the /news
view reads that file's data (through `data/news.json`). This page is the
founder's review surface. **No subscription has been placed by this build.**

## THE INBOXES

- **Inbox of record:** `somaco_protocol@proton.me` — the protocol address
  the founder designated. Future subscriptions, where still needed, are
  addressed here. No Proton connection exists; placing them stays gated.
- **Operational inbox:** the founder's existing mailbox
  `somacosf@gmail.com`, connected via the Gmail connector on 2026-12-08.
  Many newsletters already arrive there, so for those the subscription leg
  does not exist — intake reads what already lands.

## THE PRIVACY RULE (binding)

> **Allowlist, fail-closed.** Intake parses ONLY messages whose sender
> matches a sender named in this ledger. No other message is read for
> content, quoted, or recorded. The intake log names sender + subject +
> date of matched issues only. The operational mailbox is the founder's
> personal mail; this rule is the whole design.

## THE CENSUS (2026-12-08, metadata only)

Before the ledger existed, one pre-ledger look was permitted and taken:
a **metadata-only sender census** — sender / subject / date via triage
listings and header reads. No body was read. Result: of the roundup-class
newsletters, **none of the big dailies arrive**. What actually arrives is
one Beehiiv supply-chain newsletter (paused since June), one Substack
AI-product author (active), and one leadership newsletter (out of class).
Counts below are sampled minimums; the raw list endpoint's size estimates
were inconsistent through the connector and were not used.

```mermaid
flowchart LR
  A["Operational inbox<br/>somacosf@gmail.com"] -->|allowlist senders only| B["Intake parser"]
  C["Inbox of record<br/>somaco_protocol@proton.me"] -.->|future subscriptions, gated| A
  D["Public posts<br/>(Hybrid's roundup on X)"] --> B
  B --> E["Records<br/>somaco.news-records/1"]
  E --> F["rustgis-geohex seating"]
  F --> G["/news — the global AI news map"]
```

## ARRIVING (census-confirmed)

| Source | Publisher | Cadence | Sender of record | Latest issue | Status |
|---|---|---|---|---|---|
| Hybrid's AI Roundup | Mark Fenner (@markfenner) | Daily (weekday) | — (public X post) | 2026-12-08 | **seeded-active** — issue #1 parsed |
| The Chokepoint | Teng Yan | Weekly | tessara@mail.beehiiv.com | 2026-06-03 | **already-arriving (census)** — 4 issues; arrival appears paused after Jun 2026 |
| Peter Yang (Substack) | Peter Yang | Several / week | peteryang+…@substack.com (3 section addresses) | 2026-12-06 | **census-observed** — AI product interviews/tutorials; founder rules whether it enters the news class |
| Level Up Newsletter | Ethan Evans | Weekly | levelupwithethanevans@substack.com | 2026-12-03 | **census-observed — outside class** (leadership); listed so the allowlist decision is explicit |

## NOT ARRIVING — SUBSCRIPTION CANDIDATES (gated, addressed to the inbox of record)

| Source | Publisher | Cadence | Subscribe | Verification |
|---|---|---|---|---|
| The Rundown AI | Rowan Cheung | Daily | therundown.ai | Publisher site verified 2026-12-08 |
| TLDR AI | TLDR (Dan Ni) | Weekdays | tldr.tech/ai | Publisher site verified 2026-12-08 |
| Superhuman AI | Zain Kahn | Daily | superhuman.ai | Publisher site verified 2026-12-08 |
| Import AI | Jack Clark | Weekly | importai.substack.com | Publisher site verified 2026-12-08 |
| The Neuron | Noah Edelman | Daily | Beehiiv form via publisher site | Existence + platform verified; subscribe URL confirmed at subscribe time |
| The Batch | DeepLearning.AI | Weekly | Publisher site form | Existence verified; URL confirmed at subscribe time |
| One Useful Thing | Ethan Mollick | Several / week | Substack form | Existence verified; URL confirmed at subscribe time |
| Interconnects | Nathan Lambert | 1–3 / week | Substack form (free tier) | Existence verified; URL confirmed at subscribe time |
| Ben's Bites | Ben's Bites | Daily | — | **Candidate** — existence corroborated, details unverified |
| Last Week in AI | Skynet Today | Weekly | — | **Candidate** — existence corroborated, details unverified |
| AI News (smol.ai) | smol.ai | Daily | — | **UNVERIFIED candidate** — named from the founder's feed class only |

## WHAT HAPPENS NEXT (founder's review)

1. Rule on the two census-observed arrivals (Peter Yang in-class or not;
   Level Up is out-of-class unless you say otherwise).
2. Rule on The Chokepoint's paused arrival (resubscribe, or let the four
   2026 issues stand as its whole intake).
3. When you want the candidates subscribed, they go to
   `somaco_protocol@proton.me` — that act is yours or a later crew's with
   a connection in place; this build placed none.
