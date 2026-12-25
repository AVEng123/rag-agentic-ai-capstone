# ADR 0002 - Prompting Strategy for Railway Knowledge Assistant

Status: Proposed
Date: 25 December 2026
Author: Shubham Pandey

## Context

My capstone project focuses on a railway-domain Enterprise Knowledge Assistant.

The objective is to help users find information from approved technical and organisational documents, while providing source references and handling missing information correctly.

The assistant may need to answer questions about railway engineering requirements, technical procedures, testing and maintenance documentation.

Incorrect or unsupported answers must not be presented as verified facts.

## Decision

I will start with few-shot prompting for the answer-generation and structured-extraction components of the assistant.

This is based on my Week 5 Prompt Lab experiment.

Few-shot --> 100% accuracy
Structured --> 96.7% accuracy
Zero-shot --> 93.3% accuracy
Chain-of-thought --> 90% accuracy

All four strategies achieved 100% parsing success.

Few-shot produced the highest accuracy on the supplied 10-job dataset.

## Why I Selected Few-Shot

I found that providing examples helped the model follow the expected extraction format.

For railway documents, I could provide examples showing:

1. How to extract a technical requirement.
2. How to identify the relevant source document.
3. How to handle a missing value.
4. How to avoid inventing unsupported information.

However, the Week 5 results were obtained from job advertisements, not railway documents.

Therefore, few-shot is my initial choice rather than a proven winner for the railway domain.

## Alternatives Considered

Zero-shot --> Lowest extraction cost, but lower exact-match accuracy.

Structured prompting --> Fastest median response time and strong accuracy.

Chain-of-thought --> More detailed explanations, but higher cost and lower accuracy in this experiment.

## Trade-offs

Few-shot prompts require additional examples, which increase token usage.

The examples must also be relevant and accurate.

For railway applications, source verification and deterministic validation will remain necessary.

## Next Steps

I plan to test few-shot prompting on 5-10 approved or synthetic railway-domain examples.

I will evaluate answer correctness, citation quality, missing-information handling, cost and latency.

The final strategy may change after railway-domain testing.
