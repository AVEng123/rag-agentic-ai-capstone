# Week 5 Graded Mini Project - Prompt Lab

Student: Shubham Pandey

## Project Overview

This project compares four LLM prompting strategies for extracting information from job descriptions.

The four strategies tested are:

1. Zero-shot prompting
2. Few-shot prompting
3. Structured prompting
4. Chain-of-thought prompting

The objective is to extract three fields from each job description:

- Company name
- Job role
- Minimum years of experience required

## Dataset

The project uses the 10 job descriptions and reference answers provided in the assignment resources.

job_snippets.jsonl --> Contains the job descriptions.

golden_set.jsonl --> Contains the expected answers used for evaluation.

Each prompting strategy is tested against all 10 job descriptions.

## Models Used

gpt-4o-mini --> Information extraction

gpt-4o --> LLM-as-a-Judge evaluation

## Project Files

mp1_prompt_lab.py --> Main Python implementation.

job_snippets.jsonl --> Input dataset.

golden_set.jsonl --> Reference answers.

mp1_extractions.json --> Raw extraction results.

mp1_results.json --> Evaluation results.

mp1_comparison.md --> Performance comparison and error analysis.

mp1_writeup.md --> Reflection and observations.

requirements.txt --> Python dependencies.

TEST_STATUS.txt --> Execution summary.

## Environment

The project was executed in Vocareum using Python 3.10.14.

The required packages are listed in requirements.txt.

## How to Run

Open a terminal in the project directory.

Install dependencies:

    python -m pip install -r requirements.txt

Run the offline tests:

    python mp1_prompt_lab.py --self-test

Execute the experiment:

    python mp1_prompt_lab.py --run

The experiment requires valid OPENAI_API_KEY and OPENAI_BASE_URL environment variables.

Running the experiment makes actual API calls and may consume API credits or usage allowance.

To regenerate the comparison report from existing results without making API calls:

    python mp1_prompt_lab.py --report

## Evaluation Method

The extracted information is compared against the golden dataset.

Accuracy --> Measures how many extracted fields match the reference answers.

Parsing success --> Measures whether the output can be parsed into the expected JSON structure.

Cost --> Estimated from token usage using the pricing assumptions in the code.

Latency --> Measures the time taken for each extraction call.

LLM-as-a-Judge --> Uses a second model to evaluate the extracted information.

## Execution Results

The experiment was executed on 25 December 2026.

Total extraction calls --> 40

Successful extraction calls --> 40

Successful JSON parsing --> 40

Successful judge evaluations --> 40

Accuracy results:

Zero-shot --> 93.3%

Few-shot --> 100%

Structured prompting --> 96.7%

Chain-of-thought --> 90%

Few-shot prompting achieved the highest accuracy.

## Important Observations

The chain-of-thought strategy returned 0 instead of null for job J10.

This was incorrect because the advertisement did not specify a minimum experience requirement.

Some strategies also produced minor punctuation differences in company names, which affected exact-match accuracy.

The LLM judge accepted some of these punctuation differences, showing that semantic evaluation and exact matching can produce different results.

## Conclusion

For the given dataset, few-shot prompting provided the best accuracy.

The experiment also demonstrated the importance of validating extracted information against reference answers instead of relying only on the model's response.
