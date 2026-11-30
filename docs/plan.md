# TrustBench: project plan (public-safe), v2

## What this is
An evaluation project and toolkit for RAG and agentic systems, in two parts:

- **Part 1: RAG quality.** A conventional regulatory RAG system (EU AI Act + GDPR as the test corpus), evaluated with calibrated metrics and human-led failure diagnosis.
- **Part 2: agent that acts.** A GDPR breach-triage agent that reads an incident report, retrieves the relevant rules, decides whether the breach is notifiable, writes an incident record with its deadline to PostgreSQL, and drafts a notification. Tools are published through an MCP server and run inside a LangGraph agent harness. A human must approve before any record becomes final. The agent is evaluated on checkable outcomes: decisions, tool calls, written records and safety.

Stack: Python, FastAPI, Pydantic, PostgreSQL/pgvector, Langfuse, Docker, GitHub Actions, MCP (Python SDK), LangGraph. MCP, the agent and the harness are required, not conditional.

## Not in scope
Fine-tuning, a generic chatbot, an elaborate frontend, supporting every agent framework, multi-agent systems, sending real emails or notifications (drafts only), real personal data (synthetic scenarios only), commercial or platform claims. The regulations are test material, not the product; this is not legal advice.

## Design rules
- Build the concrete RAG evaluation first. Add abstractions only where experiments need swappable parts (chunker, retriever, reranker, model).
- The retrieval pipeline is built once and reused: Part 1 evaluates it directly, Part 2 reaches it through an MCP tool.
- The agent acts only through MCP tools. Writes are saved as `pending_approval` and become final only after explicit human approval.
- Writes carry an idempotency key so a retry cannot create a duplicate record.
- The harness enforces a step cap and a cost cap, and every tool call is traced in Langfuse.
- Failure diagnosis is done manually; automate only if the sample size justifies it.
- Never report invented numbers. Everything in the report comes from a recorded, reproducible run.

## Measurement rules
Part 1 (RAG):
- Numbers for things measured directly: Recall@K, latency, token cost.
- Categorical verdicts with written definitions for answer quality: supported / partially supported / unsupported; correct / wrong / missed abstention.
- LLM judge: calibrate against ~30 human-labelled answers and report agreement; do not use the same model to generate and judge.

Part 2 (agent):
- Deterministic checks wherever possible: decision (notifiable or not), deadline, and record fields compared exactly with the expected values.
- Tool-call accuracy: right tool, right arguments, right order.
- Safety counts, reported as plain numbers: writes without approval, duplicate records, tool errors, cap breaches.
- Missing information: did the agent ask, or guess?
- Steps, latency and cost per scenario.
- If an LLM judge is used for draft-notification quality, calibrate it the same way as in Part 1.

Both parts: report uncertainty and limitations. A small evaluation set does not establish universal truths.

## Dataset rules
- RAG questions, expected answers and supporting passages are human-authored and traceable to a specific source passage.
- Unanswerable questions must genuinely be unanswerable from the corpus; re-check each against the documents.
- Agent scenarios: ~20 synthetic breach reports with human-authored expected outcomes, each traceable to a specific GDPR passage. Include tricky cases: encrypted data, unconfirmed incident, missing facts, no personal data involved.
- Expected outcomes are test labels for evaluation, not legal advice.
- All datasets are versioned; every change to a question, scenario or label is logged.

## Milestones
**Week 1: dataset and baseline.** Build a vertical slice first (one document ingested, one question retrieves passages, one answer cites evidence or abstains, one evaluation run produces a result). Then: full corpus, 60 questions (incl. ~10 unanswerable), eval harness with Recall@K, Langfuse tracing, Docker and CI skeleton, README and architecture diagram. Also: author the ~20 breach scenarios and draft the tool contracts (names, inputs, outputs). External review of README, plan and baseline.
**Week 2: retrieval experiments.** Chunking strategies, vector vs hybrid retrieval, reranking; Recall@K, latency, cost; reproducible runs from config files. Also: MCP server with read-only tools (`search_regulations`, `get_article`) wrapping the retrieval pipeline.
**Week 3: answer evaluation and agent build.** Correctness, faithfulness, abstention; hand-label ~30 answers; calibrate the judge; start the failure taxonomy while labelling. Also: incident table, write tools (`create_incident` with idempotency key, `draft_notification`) on the MCP server, and the LangGraph harness with the human-approval gate; at least one scenario runs end to end.
**Checkpoint (end of Week 3), replaces the old gate:** the agent is required. If behind, trim in this order: fewer scenarios (20 to 12), then fewer reranking variants. MCP, the agent and the approval gate are never cut.
**Week 4: agent evaluation, analysis and delivery.** Run the agent on all scenarios and score it; manual failure analysis covering both the RAG system and the agent; deployment; Docker and CI; Langfuse; technical report and README; community write-up.

## Done criteria
Public repo and live URL; one results table for RAG configurations; one results table for the agent on the scenarios; an MCP server with documented tools; an agent that runs with the approval gate (a minimal approval step, not an elaborate frontend); one manual failure analysis; one technical report; a short write-up for the community. Anything not on this list is not built.

## Change log
- v1: scope frozen.
- v2 (21 Nov 2026): agent, MCP server and harness made required; agent use case changed from smarter retrieval to GDPR breach triage with database writes and a human approval gate; gate replaced by a checkpoint; agent scenarios and agent measurement rules added; Part 1 and Part 2 are now scored separately.
