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

## 2026-11-23 — Session log: ingestion pipeline built

Hours: ~4h

Built: source documents pinned; uv project on Python 3.12; Postgres + pgvector
via Docker Compose; ingestion pipeline (fetch -> chunk -> embed -> store)
implemented and run for real — Articles 1-5 of the EU AI Act (5 chunks)
embedded and stored, verified via SQLTools.

Not done: retrieval, generation, citation validation, smoke-test questions,
Recall@K — all still ahead at end of this session.

## 2026-11-24 — Session log: RAG pipeline, eval harness, first Recall@K

Hours: ~4h

Built: full RAG pipeline (retriever, generator with structured citations,
validation, pipeline) and eval harness (10 smoke-test questions, run_eval.py).
Fixed two bugs: chunker not recognizing lettered articles (Article 4a), and
psycopg/pgvector type-casting for the `<=>` operator. Ran the first real
eval — see docs/results-log.md for the recorded metrics row. The one notable
qualitative finding (Q09 abstention failure) is detailed there and isn't
repeated here.

Not done yet: corpus still limited to Articles 1-5+4a; full 60-question
dataset, GDPR ingestion, Week 2/3 work all still ahead.

## 2026-11-30 — Session log: corpus extended with Recitals 1-30

Hours: ~4.5h

Built: corpus split into two raw files (articles vs. recitals, each with own
source/version); chunker extended for Recital headers with a mode parameter;
propagated the new Chunk shape through store/retriever/generator/run_eval.
Re-ran ingestion: 36 chunks (6 articles + 30 recitals) stored. See the
chunker mode-bug entry above (same date) for the bug found along the way.

Not done: Regulation 2026/1744's own recitals; automated EUR-Lex parser (both
already logged as deferred above); re-running the 10-question eval against
the expanded corpus — next session, since Q09/Q10's "unanswerable" assumption
needs re-checking now that Recitals may discuss high-risk AI concepts the
Articles-only corpus didn't have.

## 2026-11-30 — Plan v2 adopted

docs/plan.md updated to v2 (previously only existed in a separate sprint-planning
chat, not committed to the repo — this was an oversight, now corrected). v2 adds
a required Part 2: a GDPR breach-triage agent (MCP server, LangGraph harness,
human-approval gate, Postgres writes), replacing v1's conditional Week-3 gate
with a mandatory requirement. All work so far (ingestion, RAG pipeline, eval
harness) is Part 1 and remains valid under v2 — Part 1's design/measurement/
dataset rules are unchanged. Part 2 work (MCP tools, breach scenarios, agent
harness) has not started.

## 2026-11-30 — GDPR Article 33/34/4(12) text ingested for scenario verification

Real text of GDPR Article 4(12) (breach definition), Article 33 (authority
notification), and Article 34 (data subject notification) saved to
data/raw/gdpr_articles_subset.txt. Used to verify BR01/BR02 scenario
assumptions: confirmed Article 33's exemption threshold ("unlikely to result
in a risk") is lower/broader than Article 34's ("likely to result in a HIGH
risk") — this asymmetry caused a real inconsistency found in BR01 (risk_level
medium couldn't support notifiable_to_data_subjects: true) which was fixed by
raising BR01 to risk_level: high with strengthened narrative/reasoning_factors
(BR01 v2). BR02's reasoning about Article 34(3)(a)'s encryption exemption
matched the real text closely. Article 4's full Definitions list (points 1-26
except 12) is not ingested — only the breach definition was needed.

## 2026-11-30 — Correction: Articles 6-30 not yet ingested

Today's sprint plan item "ingest the full corpus" was only partially completed:
Recitals 1-30 were added, but Articles 6-30 were not. data/raw/eu_ai_act_articles_subset.txt
still contains only Articles 1, 2, 3, 4, 4a, 5 — unchanged from the previous session.
This was briefly misreported as "fully complete" in conversation before being
caught and corrected. Next session should start by copying Articles 6-30 from
the pinned EUR-Lex consolidated HTML (same source as Articles 1-5+4a, see
2026-11-23 entry) into eu_ai_act_articles_subset.txt, re-running ingestion,
and checking chunk count per article — exactly as originally planned today.

## 2026-12-02 — Articles 6-30 ingested; corpus now Articles 1-30(+4a) and Recitals 1-30

Completed the item deferred from 2026-11-30 above: Articles 6-30 copied from
the same pinned EUR-Lex consolidated source used for Articles 1-5+4a (see
2026-11-23 entry) into data/raw/eu_ai_act_articles_subset.txt. Re-ran
ingestion (run_ingest.py always re-processes both the articles and recitals
files in full — there is no incremental/selective mode).

Result, verified directly against the database (not just the ingestion
script's own printed summary): 61 chunks total for doc_id
eu_ai_act_2024_1689 — 31 article chunks (Articles 1-30, including 4a) and 30
recital chunks (Recitals 1-30), chunk_index 0-60 contiguous with no gaps and
no duplicates. No chunker mode-bug or count mismatch this time.

Found and fixed a latent bug while verifying: src/trustbench/ingest/store.py
defined get_connection() twice; the second definition (no register_vector()
call) silently shadowed the first. Removed the duplicate, keeping the
vector-aware version. Re-ran ingestion afterward to confirm no regression.

Not done yet: re-running the 10-question eval against this expanded corpus
(still pending from 2026-11-30 — Q09/Q10's "unanswerable" labels still need
re-checking); full GDPR corpus ingestion (still only the 3-article Art.
4(12)/33/34 excerpt); the full 60-question dataset; the remaining ~18 breach
scenarios; MCP tool contracts.