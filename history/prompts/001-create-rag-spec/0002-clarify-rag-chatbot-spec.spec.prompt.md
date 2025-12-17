---
id: 0002
title: Clarify RAG Chatbot Spec
stage: spec
date: 2025-12-09
surface: agent
model: gemini-pro
feature: 001-create-rag-spec
branch: 001-create-rag-spec
user: [user]
command: /sp.clarify
labels: [clarification, spec]
links:
  spec: specs/001-create-rag-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-create-rag-spec/spec.md
tests:
  []
---

## Prompt

Context: Clarify ambiguous design choices and return final answers to each clarifying question so engineers can act without waiting. Return JSON array: [ { "question": "Should selected-text mode bypass retrieval?", "answer": "Yes — if user selected text, the system will skip vector retrieval and only use selected_text provided in request. If selected text is too short (<200 chars), system should optionally expand by nearby paragraphs but only when user opts-in." }, { "question": "Where to store embeddings?", "answer": "Store in Qdrant with metadata: {doc_id, chapter, position, source_url, text_snippet}. Persist mapping to Neon Postgres for metadata and provenance queries." }, { "question": "Who can access GEMINI_API_KEY?", "answer": "Server only. Client uses proxied endpoints. DO NOT embed GEMINI_API_KEY in client JS." }, { "question": "Rate-limits and quotas?", "answer": "Implement server-side rate-limiting, per-IP and per-user tokens; configure retries and circuit-breaker." } ] Also return a short "open questions" list for product decisions that require stakeholder input (e.g., user privacy retention period, offline caching).

## Response snapshot

```json
[
  {
    "question": "Should selected-text mode bypass retrieval?",
    "answer": "Yes — if user selected text, the system will skip vector retrieval and only use selected_text provided in request. If selected text is too short (<200 chars), system should optionally expand by nearby paragraphs but only when user opts-in."
  },
  {
    "question": "Where to store embeddings?",
    "answer": "Store in Qdrant with metadata: {doc_id, chapter, position, source_url, text_snippet}. Persist mapping to Neon Postgres for metadata and provenance queries."
  },
  {
    "question": "Who can access GEMINI_API_KEY?",
    "answer": "Server only. Client uses proxied endpoints. DO NOT embed GEMINI_API_KEY in client JS."
  },
  {
    "question": "Rate-limits and quotas?",
    "answer": "Implement server-side rate-limiting, per-IP and per-user tokens; configure retries and circuit-breaker."
  }
]
```

**Open Questions for Stakeholders:**

- What is the data retention policy for user interactions (even if anonymized)?
- Should there be an offline caching strategy for the book content to improve performance and reduce API calls?
- What is the desired behavior for handling off-topic or abusive questions?
- How should the system respond if a user has selected text but asks a completely unrelated question?

## Outcome

- ✅ Impact: {{OUTCOME_IMPACT}}
- 🧪 Tests: {{TESTS_SUMMARY}}
- 📁 Files: {{FILES_SUMMARY}}
- 🔁 Next prompts: {{NEXT_PROMPTS}}
- 🧠 Reflection: {{REFLECTION_NOTE}}

## Evaluation notes (flywheel)

- Failure modes observed: {{FAILURE_MODES}}
- Graders run and results (PASS/FAIL): {{GRADER_RESULTS}}
- Prompt variant (if applicable): {{PROMPT_VARIANT_ID}}
- Next experiment (smallest change to try): {{NEXT_EXPERIMENT}}