"""Week 4 controlled-context railway comparison, using actual API results."""
from __future__ import annotations
import argparse
import asyncio
import csv
from pathlib import Path
from openai import AsyncOpenAI
from src.pipeline.cost import cost_from_usage

async def run(args):
    with Path(args.questions).open(encoding="utf-8", newline="") as handle:
        questions = list(csv.DictReader(handle))
    required = {"question", "context", "source_url", "difficulty"}
    if len(questions) != 10 or any(not required <= row.keys() or any(not row[k].strip() for k in required) for row in questions):
        raise ValueError("Provide exactly ten complete question,context,source_url,difficulty rows")
    if sum(row["difficulty"] == "hard" for row in questions) < 2:
        raise ValueError("At least two questions must be marked hard")
    models = [m.strip() for m in args.models.split(",")]
    if len(models) != 2 or len(set(models)) != 2:
        raise ValueError("Supply two different model names")
    # All results are real API responses, not synthetic or fake-provider data.
    client = AsyncOpenAI()
    results = []
    for idx, row in enumerate(questions, 1):
        for model in models:
            print(f"Running {idx}/10 on {model}", flush=True)
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "Answer only from the supplied reference excerpt. If it does not establish a fact, say so. Do not invent sources or operational instructions. Keep answers concise."},
                    {"role": "user", "content": f"Reference excerpt:\n{row['context']}\n\nQuestion: {row['question']}"},
                ],
            )
            usage = response.usage
            results.append({
                "number": idx, "model": model, "question": row["question"],
                "difficulty": row["difficulty"], "source_url": row["source_url"],
                "answer": response.choices[0].message.content or "",
                "input_tokens": usage.prompt_tokens, "output_tokens": usage.completion_tokens,
                "cost": cost_from_usage(model, usage),
            })
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        file.write("# Week 4: Indian railway two-model comparison\n\n")
        file.write("**Method:** 10 publicly sourced railway questions; the same short, manually curated reference excerpt supplied to both models. These are real API responses, not a retrieval-pipeline evaluation. Source excerpts are paraphrases and should be checked against the linked primary documents.\n\n")
        file.write("**Pricing note:** Costs use the configured USD-per-million-token rates in `src/pipeline/cost.py`; verify rates against current provider pricing.\n\n")
        file.write("## Cost summary\n\n| Model | Answers | Input tokens | Output tokens | Total USD | Average USD | <= $0.01 avg |\n|---|---:|---:|---:|---:|---:|---|\n")
        for model in models:
            items = [r for r in results if r["model"] == model]
            total = sum(r["cost"] for r in items)
            average = total / len(items)
            file.write(f"| {model} | {len(items)} | {sum(r['input_tokens'] for r in items)} | {sum(r['output_tokens'] for r in items)} | ${total:.8f} | ${average:.8f} | {'Yes' if average <= 0.01 else 'No'} |\n")
        file.write("\n## Individual answers\n\n")
        for idx, row in enumerate(questions, 1):
            file.write(f"### Q{idx} ({row['difficulty']}): {row['question']}\n\nReference: {row['source_url']}\n\n")
            for result in [r for r in results if r["number"] == idx]:
                file.write(f"**{result['model']}** (input {result['input_tokens']}, output {result['output_tokens']}, cost ${result['cost']:.8f}):\n\n{result['answer']}\n\n")
        file.write("## Quality assessment and default-model decision\n\n")
        file.write("TODO: Manually assess accuracy against the primary sources, especially hard Q9 and Q10.\n\n")
        file.write("TODO: Quote one meaningful contrasting answer pair and explain the difference.\n\n")
        file.write("TODO: Choose the default model based on observed quality, total/average cost, and the $0.01 budget.\n")
    print(f"Saved {len(results)} actual responses to {output}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", default="data/questions.csv")
    parser.add_argument("--models", default="gpt-4o-mini,gpt-4o")
    parser.add_argument("--out", default="docs/lab4-model-comparison.md")
    asyncio.run(run(parser.parse_args()))
