# ADR 0001 - Indian Railways Engineering Knowledge Assistant

Status: Proposed
Date: 25 December 2026
Author: Shubham Pandey

## 1. Context

Railway engineering work involves reading technical specifications, system requirements, interface documents and testing procedures.

These documents can be lengthy, and relevant information may be spread across several specifications.

An engineer may need to search multiple documents to find a particular requirement, understand an interface or identify the correct testing reference.

This manual process can take time, especially when documents contain multiple versions and amendments.

For my capstone project, I want to explore whether a knowledge assistant can make this information easier to find while keeping answers connected to their original sources.

## 2. Problem Statement

The main problem I want to address is the time and effort required to locate specific technical information from railway engineering documentation.

The proposed assistant should help users:

- Find relevant technical requirements.
- Identify the document containing a particular definition.
- Locate information about system interfaces.
- Find references to testing and validation procedures.
- Understand when the available documents do not contain an answer.

The assistant must not invent technical information or present unsupported answers as verified facts.

## 3. Decision

I propose developing an Indian Railways Engineering Knowledge Assistant (IREKA).

IREKA will be designed as an internal knowledge assistant for a simulated railway engineering organisation.

The initial knowledge library will contain curated technical documents published by Indian Railways and RDSO.

The assistant will use Retrieval-Augmented Generation (RAG) to retrieve relevant document passages and generate answers supported by citations.

This organisational setting is provisional and requires instructor confirmation.

## 4. Initial Scope

The first version will focus on two knowledge areas.

### Kavach Requirements and Interfaces

This area will cover:

- Kavach system requirements.
- Onboard and stationary equipment.
- Mode transitions.
- Communication interfaces.
- Configuration parameters.

### Kavach Testing and Validation

This area will cover:

- Functional testing.
- Interoperability testing.
- Site acceptance testing.
- Verification procedures.
- Test documentation.

The initial corpus target is 10-20 documents, subject to source approval, document-length requirements and reuse permissions.

## 5. Out of Scope

The assistant will not:

- Control trains or railway equipment.
- Generate operational commands for live railway systems.
- Replace engineering approval or safety assessment.
- Invent missing technical requirements.
- Automatically modify specifications.
- Use confidential company documentation without permission.

The system is intended for document-based information retrieval and question answering.

## 6. Stakeholders

The proposed users are:

1. Railway software engineers who need requirement and interface references.
2. Railway test engineers who need testing and validation information.
3. Signalling engineers who need technical specifications and interface information.
4. Technical documentation owners who maintain approved document versions.

Detailed fictional personas will be documented separately in the stakeholder map.

## 7. Technology Approach

The proposed technology stack includes:

- Python for application development.
- FastAPI for the question-answering API.
- Pydantic for request and response validation.
- A document-processing pipeline for text extraction.
- A retrieval component for finding relevant passages.
- An LLM for generating document-grounded answers.
- An evaluation framework using a golden question dataset.

At Milestone 1, the API and evaluation components will be implemented as a basic skeleton.

The complete RAG pipeline will be developed in later milestones.

## 8. Proposed KPIs

The following targets are provisional.

### KPI 1: Grounded Answer Accuracy

Target: At least 90% on the answerable evaluation questions.

Baseline: Not measured yet.

Reason: Technical answers should match the approved reference documents.

### KPI 2: Citation Correctness

Target: At least 95% of generated citations should point to passages supporting the answer.

Baseline: Not measured yet.

Reason: Engineers need to verify information against the original source.

### KPI 3: Response Time

Target: Median response time below 5 seconds during future integration testing.

Baseline: Not measured yet.

Reason: The assistant should reduce the effort required to search technical documentation manually.

These targets will be reviewed after baseline measurements are available.

## 9. Alternatives Considered

### Alternative 1: Continue Manual Document Searching

This requires no additional software development.

However, users must search documents individually and manually compare relevant information.

I did not select this as the primary solution because it does not directly address the information-retrieval problem.

### Alternative 2: General-Purpose LLM Chatbot

A general-purpose chatbot would be easier to prototype.

However, it could generate answers without retrieving information from the approved document collection.

I rejected this approach because source traceability is important for technical railway information.

### Alternative 3: Search-Only Document Portal

A search-only portal could return matching documents without generating answers.

This would reduce the risk of unsupported generated statements.

However, users would still need to interpret and combine information manually.

I will retain document search as an important component of the proposed RAG solution.

## 10. Risks and Uncertainties

The main risks are:

- Some publicly available documents may not permit redistribution.
- Different document versions may contain conflicting requirements.
- The assistant may retrieve irrelevant passages.
- An LLM may generate an unsupported technical explanation.
- The initial corpus may not satisfy the required document-length or topic-coverage rules.
- Public railway specifications may not fully satisfy the programme's internal enterprise knowledge requirement.

The last point has been raised with the instructor for clarification.

## 11. Current Decision Status

This ADR is a proposed scope decision.

The railway domain and initial technical focus have been selected.

The final organisational setting, corpus approval and KPI targets remain subject to review.

The ADR will be updated through a documented decision if instructor feedback requires changes.
