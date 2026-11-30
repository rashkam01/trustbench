# Decisions log

Dated, one decision per entry. Append-only.
XML wasn't offered and HTML was used instead — that satisfies the "document why HTML was selected" part of our resolved decision.

## 2026-11-23 — Source documents

- EU AI Act: Regulation (EU) 2024/1689, amended by Regulation (EU) 2026/1744.
  Consolidated version 27.07.2026 (001.001).
  https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727
  Only HTML/PDF offered on EUR-Lex (no XML) — using HTML as source format.
  Note: EUR-Lex text is a documentation tool with no legal effect; the authentic
  text is the Official Journal. Acceptable here since the regulations are test
  material, not legal advice (matches project scope).

- GDPR: Regulation (EU) 2016/679.
  Consolidated version 04.05.2016.
  https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02016R0679-20160504
  Only HTML/PDF offered on EUR-Lex (no XML) — using HTML as source format.

- Week 1 vertical slice ingests only the EU AI Act (Recitals + Articles 1–30).
  GDPR ingestion is deferred to the full-corpus build.

## 2026-11-30 — Recitals added; corpus split into two source files

- Recitals 1-30 of the EU AI Act added, sourced from the original enactment
  (Regulation (EU) 2024/1689, original enactment, 12.7.2024 — OJ publication
  date, not the 13 June 2024 adoption date), not the 2026 consolidated version
  used for Articles — consolidated texts on EUR-Lex don't carry recitals
  forward after amendments.
  https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689

- Corpus is now split across two raw files (eu_ai_act_articles_subset.txt,
  eu_ai_act_recitals_subset.txt), each with its own known source/version in
  code (fetch_source.py), rather than one file with inline text markers.

- Each chunk's metadata now carries kind, label, and source, so articles and
  recitals from two different document versions coexist under one doc_id
  without ambiguity.

- Deferred: Regulation (EU) 2026/1744's own recitals (the amendment's
  reasoning, as opposed to the base Act's) — not ingested yet, would need a
  third source plus numbering disambiguation.

## 2026-11-30 — Chunker bug: recital regex matched numbered sub-points inside articles

Found while ingesting recitals for the first time: RECITAL_HEADER (matches
"(N)") also matched numbered definitions/sub-clauses inside Articles (e.g.
Article 3's Definitions), producing 106 chunks instead of ~36. Fixed by giving
chunk() an explicit mode ("article" vs "recital") so each file is only scanned
for the pattern that actually applies to it. Caught before bad data was
stored only because a separate Docker connection drop failed that run before
the storage step — the incorrect 106-chunk embedding call was still a real
(tiny) cost.