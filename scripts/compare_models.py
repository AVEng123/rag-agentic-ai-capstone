"""Compare real model responses to corpus-specific CSV questions."""
import argparse
import asyncio
import csv
from pathlib import Path
from openai import AsyncOpenAI
from src.pipeline.cost import cost_from_usage

async def run(args):
    questions = list(csv.DictReader(Path(args.questions).open(encoding="utf-8", newline="")))
    if len(questions) != 10 or any(not row.get("question", "").strip() for row in questions):
        raise ValueError("CSV must have exactly ten nonempty rows under the 'question' header")
    client = AsyncOpenAI()
    models = args.models.split(",")
    results = []
    for row in questions:
        for model in models:
            response = await client.chat.completions.create(model=model, messages=[{"role": "user", "content": row["question"]}])
            results.append((row["question"], model, response.choices[0].message.content or "", cost_from_usage(model, response.usage)))
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        file.write("# Week 4 model comparison (real API responses)\n\n")
        for index, (question, model, answer, cost) in enumerate(results, 1):
            file.write(f"## Result {index}: {model}\n\n**Question:** {question}\n\n**Cost (USD):** {cost:.8f}\n\n**Answer:**\n\n{answer}\n\n")
        file.write("## Analysis and decision\n\nTODO: Quote a contrasting answer pair and explain the difference.\n\nTODO: Choose a default model using quality and measured cost.\n")
    print(f"Wrote {output}; add analysis and decision before final submission")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", required=True)
    parser.add_argument("--models", default="gpt-4o-mini,gpt-4o")
    parser.add_argument("--out", default="docs/lab4-model-comparison.md")
    asyncio.run(run(parser.parse_args()))
