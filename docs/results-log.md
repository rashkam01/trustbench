# Results log

Every evaluation run is recorded here, newest at the bottom. Only numbers from recorded, reproducible runs. No invented or estimated numbers.

| Date | Run id | Commit | Config | Dataset version | Split | Recall@K | Latency (p50/p95) | Cost | % correct | % grounded | % correct abstention | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-24 | slice_run_20261124T110218Z | 4eaa19b | gpt-4o-mini / text-embedding-3-small, K=5, one-chunk-per-article | slice_questions.jsonl (10 cases: 8 answerable, 2 unanswerable) | dev (smoke test, not a held-out split) | 8/8 = 1.00 (n=8 answerable; corpus was only 6 chunks, so not yet a meaningful signal) | 3221.9 / 13476.8 ms | ~$0.012 (72,802 prompt + 1,653 completion tokens, gpt-4o-mini) | not measured (no human labels yet) | 10/10 (structural citation-existence check only — see note) | 1/2 = 50% | % grounded is 10/10 including Q09, which is a known faithfulness failure (speculated using a real but insufficient citation) that structural grounding can't catch — see docs/decisions.md 2026-11-24 for detail. |

<!-- The test split is not evaluated until configs are frozen. -->