# Results log

Dated, one run per entry. Smoke tests are labelled explicitly as smoke tests, not evaluation findings.

## 2026-11-23 — Vertical slice: ingestion stage

Hours: ~4h

Done:
- Pinned EU AI Act (consolidated 27.07.2026) and GDPR (consolidated 04.05.2016) source documents.
- uv project on Python 3.12; Postgres + pgvector running via Docker Compose.
- Ingestion pipeline (fetch -> chunk -> embed -> store) implemented and run for real.
- Result: Articles 1-5 of the EU AI Act chunked into 5 chunks (one per article),
  embedded with text-embedding-3-small, stored in Postgres with deterministic chunk IDs.
  Verified visually via SQLTools: 5 rows in `chunks`, 1 row in `documents`.

Not done: retrieval, generation, citation validation, smoke-test questions, Recall@K.
This is an ingestion milestone, not an evaluation finding.

## 2026-11-24 — Retrieval, generation, citation validation, and first smoke-test Recall@K

Hours: ~4h

Done:
- Built and verified the full RAG pipeline end-to-end (retriever, generator with
  structured citations, validation, pipeline).
- Fixed two real bugs: chunker not recognizing lettered articles (Article 4a),
  and psycopg/pgvector type-casting for the `<=>` operator.
- Wrote 10 smoke-test questions (8 answerable, 2 deliberately unanswerable).
- Ran run_eval.py for real against all 10 questions.

Results (smoke test, not an evaluation finding):
- Recall@5: 8/8 = 1.00 across the 8 answerable questions. Not yet a meaningful
  signal — corpus had only 6 total chunks, so top-5 retrieval covered nearly
  the entire corpus by construction.
- Correct abstentions: 1/2. Q10 abstained correctly (zero citations). Q09
  failed to abstain: the question asked about high-risk classification
  criteria (Article 6, not ingested); the model noticed a cross-reference to
  Article 6 inside the retrieved Article 2 chunk and used it to construct a
  speculative answer rather than abstaining. Passed structural grounding
  validation (both citations were real retrieved chunks) despite being a
  substantive faithfulness failure — citation-existence checking cannot catch
  "real but insufficient" citations, only fabricated ones.

Not done yet: corpus still limited to Articles 1-5+4a; full 60-question
dataset, GDPR ingestion, Week 2/3 work all still ahead.

## 2026-11-30 — Corpus extended to Articles 1-5+4a and Recitals 1-30

Hours: ~4.5h

Done:
- Confirmed source-document decision (2026-11-23) was already complete, skipped re-doing it.
- Split corpus into two raw files by actual source document/version; provenance now in code, not inline markers.
- Extended chunker for Recital headers; found and fixed a real regex bug (see decisions.md) that mis-chunked numbered definitions inside Articles as fake recitals.
- Propagated the new Chunk shape (kind/label/source) through store.py, retriever.py, generator.py, run_eval.py.
- Re-ran ingestion: 36 chunks (6 articles + 30 recitals) embedded and stored, verified via per-chunk printout before storage.

Not done:
- Regulation 2026/1744's own recitals — deferred.
- Automated EUR-Lex parser — deferred (backlog item logged 2026-11-30).
- Re-running the 10-question eval against the expanded corpus — next session. Worth flagging now: Recitals often preview concepts (including high-risk AI framing) before the Articles that formally define them, so Q09/Q10's "unanswerable" assumption should be re-checked against the new corpus, not assumed to still hold.