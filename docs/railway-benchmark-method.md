# Week 4 railway benchmark method

This public-data comparison uses ten Indian railway questions, including two difficult questions about operational limits and reliability claims. Each question is paired with a short, manually curated paraphrase of an official Indian Railways, Railway Board, RDSO or DFCCIL source. Source URLs are in `data/questions.csv`.

Both models receive the same reference excerpt and question. The experiment measures response quality and token cost in a **controlled-context QA** setting. It does **not** test document retrieval, chunking, ranking or true end-to-end RAG grounding. The Week 3 pipeline's original fake-provider test evidence is preserved.

Review each model answer against the linked primary source. Check factual accuracy, refusal to invent unsupported operational details, and whether uncertainty is handled correctly. Pay particular attention to Q9 and Q10. Do not use generated answers for operational railway safety decisions.

Run from the repository root with authorized API credentials:

```bash
python3 -m scripts.compare_models --questions data/questions.csv --models gpt-4o-mini,gpt-4o --out docs/lab4-model-comparison.md
```

This sends **20 paid API requests**. The script writes the report only after all requests succeed. It reports token usage, calculated cost per answer, totals, averages and whether each model meets the $0.01 average budget. Costs are estimates using `src/pipeline/cost.py` rates, which must be checked against current provider pricing.

The report deliberately leaves qualitative evaluation and the default-model choice for manual review. Do not remove TODOs until real answers have been inspected.
