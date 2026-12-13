# Week 4 verification and remaining acceptance criteria

## Offline checks

- Week 3 public routes remain available: `/health`, `/ask_batched`, `/ask`.
- The public response adds `confidence`, `sources`, and `schema_version` without removing Week 3 fields.
- Fake mode returns a zero-dollar **simulated** cost because that is what the repository's fake provider implements.
- Unit tests exercise tool-call parsing, response-usage cost calculation, real-provider streaming chunk handling, and SQLite persistence with mocked OpenAI responses. These do not establish live API behavior.
- `src/pipeline/models.py` and `src/pipeline/service.py` retain their Week 3 contract.

## Pending live checks (do not claim complete until performed)

- Provide ten genuine corpus-specific questions in `data/questions.csv` (header: `question`). The repository had no corpus data at the start of Week 4.
- Run `python3 -m scripts.compare_models --questions data/questions.csv --models gpt-4o-mini,gpt-4o --out docs/lab4-model-comparison.md` with authorized OpenAI credentials and real access.
- Replace the generated TODOs with one quoted answer pair, comparative quality analysis, measured costs, and a justified default model.
- Verify live `POST /ask` token streaming and `POST /ask_batched` real costs.
- Check current provider prices and the <= $0.01 average-answer budget against measured usage.
- Create the PR and merge only after all required checks are satisfied.

## Versioning

`v1` is additive. Breaking changes require `v2` served alongside `v1` for at least two weeks. Version negotiation is a documented future rule, not an implemented endpoint feature.
