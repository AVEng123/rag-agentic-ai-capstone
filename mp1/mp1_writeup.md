# Week 5 Mini Project - Prompt Lab Reflection

Name: Shubham Pandey
Date: 25 December 2026

## 1. Which strategy won, and on what dimension? (Accuracy? Parse rate? Cost?)

For this project, I compared four prompting strategies using 10 job descriptions. I ran 40 extraction calls with GPT-4o-mini and evaluated the outputs against the provided golden dataset. All 40 calls completed successfully, and every response could be parsed.

Few-shot prompting performed best in terms of accuracy. My results were:

Zero-shot --> 93.3% accuracy
Few-shot --> 100% accuracy
Structured --> 96.7% accuracy
Chain-of-thought --> 90% accuracy

All four achieved 100% parsing success.

Zero-shot had the lowest extraction cost at $0.000319 for 10 calls, while structured prompting had the lowest median latency at 1.294 seconds.

Few-shot cost $0.000467 for 10 calls and had a median latency of 1.353 seconds. I would choose it as the overall winner because it correctly extracted all 30 fields.

## 2. What surprised you?

Before running the experiment, I expected chain-of-thought prompting to perform better because it asked the model to explain its reasoning.

However, it had the lowest accuracy, highest extraction cost ($0.001015) and slowest median latency (2.844 seconds).

The most interesting mistake was in job J10. The advertisement did not specify any minimum experience requirement, so the expected value was null. Chain-of-thought returned 0 instead.

I understood that these values mean different things. Null means the information is missing, while 0 means no experience is required.

I also noticed punctuation differences in company names such as Northwind Ltd. The exact-match evaluation counted these as errors, but the LLM judge accepted them.

This showed me that a response can be meaningful without matching the reference text exactly.

## 3. For your capstone domain, which strategy would you reach for first? Justify in 2-3 sentences.

For my railway-domain Enterprise Knowledge Assistant, I would start with few-shot prompting because railway technical documents contain specific requirements, field definitions and numerical values that must be interpreted carefully. Providing examples of correct answers, missing information and source references could help the model follow the expected format. I would still validate answers against approved documents because incorrect technical information could affect engineering decisions.

## 4. If you had another day, what would you try next?

I would first increase the dataset beyond 10 job descriptions and include more examples with unclear requirements, numerical ranges and missing information.

I would also improve the chain-of-thought prompt to explain the difference between null and 0, then test whether that fixes the J10 mistake.

Another improvement would be comparing results across repeated runs and testing a different extraction model.

Finally, I would investigate whether punctuation normalisation improves exact-match accuracy without hiding genuine extraction errors.

## Final Learning

This was my first practical comparison of prompting strategies using measurable results. I learned that longer explanations do not automatically produce better answers.

For this task, few-shot prompting gave the most accurate results. I also understood why golden datasets, deterministic checks and LLM-based evaluation are useful together.
