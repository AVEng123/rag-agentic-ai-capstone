# Week 4 implementation and usage guide

## Purpose and architecture

This capstone exposes a stable HTTP contract while keeping its Week 3 pipeline independent.
The client sends `AskRequest.question` to FastAPI (`api/main.py`); the API returns
`AskResponse` from `api/models.py`. Internal pipeline `Question` and `Answer`
remain separate in `src/pipeline/models.py`. **Do not replace or rename those
internal models to match the lab guide's different repository layout.**

## What changed

| Component | Purpose |
|---|---|
| `api/models.py` | Add optional `confidence`, `sources`, and `schema_version` to the public answer. |
| `api/main.py` | Force an `answer_question` tool call for live structured answers; preserve fake mode; provide provider-native live streaming. |
| `src/pipeline/cost.py` | Calculate USD estimates from prompt/completion usage and configured model rates. |
| `src/pipeline/store.py` | Create/migrate SQLite `answers` with `cost_usd`, `model`, `schema_version`. |
| `scripts/compare_models.py` | Execute exactly ten supplied questions against two models and save answers and costs. |
| `docs/adr/0002-api-contract.md` | Document additive `v1` changes, parallel `v2` rollout, and cost target. |
| `ui/week04_app.py` | Optional interactive chat UI with structured and streaming modes. |

## Run on Vocareum

From `~/rag-agentic-ai-capstone`, keep two terminals open:

**Terminal A (API):**

```bash
uvicorn api.main:app --reload --port 8000 --root-path /proxy/8000
```

**Terminal B (interactive UI):**

```bash
python3 -m streamlit run ui/week04_app.py --server.port 8501 --server.address 0.0.0.0
```

Open the lab's forwarded port 8501 address. The UI calls `http://127.0.0.1:8000`
from the lab process; do **not** put the browser's `/proxy/8000` path into its API URL.
On a laptop, omit Uvicorn's `--root-path` flag.

The sidebar checks API health, chooses structured vs streaming answers, and clears
conversation history. Structured mode shows confidence, sources, retries, cost,
and schema version. Streaming mode shows incremental text but does not claim
structured metadata from the plain-text endpoint.

## Check the API

```bash
python3 -m pytest -q
curl -s http://localhost:8000/health
curl -s -X POST http://localhost:8000/ask_batched -H 'Content-Type: application/json' -d '{"question":"What is RAG?"}'
curl -N -X POST http://localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"Explain async programming."}'
```

The existing fake provider returns `cost_usd: 0.0`, confidence `0.5`, empty
sources, and schema `v1`. These are fallback values, not live-model measurements.
The fake stream is deliberately simulated. Live streaming requires an authorized
OpenAI key and `USE_FAKE_LLM=false`.

## Real-model verification and comparison (not yet completed)

1. Supply your **own actual corpus** and ten questions in `data/questions.csv`
   with a single column named `question`. Include at least two difficult cases.
2. Use authorized credentials in the lab environment, **never commit keys**.
3. Set `USE_FAKE_LLM=false` and `OPENAI_MODEL=gpt-4o-mini` for live API testing.
4. Run `python3 -m scripts.compare_models --questions data/questions.csv --models gpt-4o-mini,gpt-4o --out docs/lab4-model-comparison.md`.
5. Replace the generated report's TODOs with one quoted answer pair, comparative
   quality analysis, measured costs, and a justified default model decision.
6. Check current official pricing before interpreting costs. The rates in
   `src/pipeline/cost.py` are configurable estimates, not a verified live quote.
7. Check whether average measured answer cost meets the $0.01 budget.

**Caveat:** The repository currently has no retrieval corpus. The `sources`
field reflects model-provided IDs, not verified retrieval citations. Do not
represent this as a fully grounded RAG system without a retrieval layer.

## Versioning and release

Additive fields with defaults stay on `v1`. Removing/renaming fields or changing
types requires `v2`, served in parallel with `v1` for at least two weeks.
Version selection by header/query is a future rule and **not yet implemented**.

Run all tests, check the Git diff, push `week-04`, and create a PR into `main`.
Only merge once the live comparison and other required lab checks are complete.
