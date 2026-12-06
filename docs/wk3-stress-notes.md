# Week 3 stress notes

The API was tested in Vocareum using fake-provider mode. This measures the API
and pipeline behavior without consuming paid model tokens.

## 1. Bad requests

### What I sent

- An empty JSON object
- An empty question string
- A request using text instead of question

### What happened

- missing question: HTTP 422 in 0.0026 seconds
- empty question: HTTP 422 in 0.0019 seconds
- wrong field: HTTP 422 in 0.0020 seconds

All malformed requests were rejected by FastAPI validation before reaching the
LLM provider.

### What I'd change

Keep schema validation at the API boundary. Add a custom, stable error format
only if external clients require it. Internal exception details should not be
returned.

## 2. A 5,000-character question

### What I sent

A question containing exactly 5,000 ASCII characters.

### What happened

- One-line question: HTTP 200 in 0.0128 seconds
- 5,000-character question: HTTP 422 in 0.0019 seconds
- Long-response preview: {"detail":[{"type":"string_too_long","loc":["body","question"],"msg":"String should have at most 4000 characters","input":"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA

The long request was rejected because the public request model limits questions
to 4,000 characters. It did not reach the provider, so its model cost was zero.

### What I'd change

Retain and document the 4,000-character limit. Future document ingestion should
use uploads and chunking rather than very large interactive questions.

## 3. A disconnect mid-stream

### What I sent

A streaming POST to /ask with curl limited to 0.12 seconds, forcing the client
to stop before the complete response finished.

### What happened

- curl exit code: 28
- Partial output: RAG stands for retrieval-augmented generation. 
- curl diagnostic: curl: (28) Operation timed out after 120 milliseconds with 47 bytes received

- /health afterwards: {"status":"ok","provider":"fake"}

The API remained available after the client-side interruption.

### What I'd change

When provider-native streaming is implemented, explicitly handle asyncio
cancellation and stop upstream generation when a client disconnects. Record a
cancellation metric without recording prompt content.

## 4. 20 requests, 5 at a time

### What I sent

Twenty POST requests to /ask_batched, limited to five concurrent requests.

### What happened

- Requested: 20
- Succeeded: 20
- Failed: 0
- Total wall time: 0.0677 seconds
- Minimum latency: 0.0123 seconds
- p50 latency: 0.0145 seconds
- p95 latency: 0.0208 seconds
- Maximum latency: 0.0214 seconds

Measurements used the deterministic fake provider and do not represent OpenAI
network latency or production model throughput.

### What I'd change

Add a global concurrency limit before real-provider traffic. Return HTTP 429
when capacity is exhausted and collect latency, retry, cancellation, and
provider-error metrics.
