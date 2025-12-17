---
id: 0001
title: Create Detailed RAG Chatbot Spec
stage: spec
date: 2025-12-09
surface: agent
model: gemini-pro
feature: 001-create-rag-spec
branch: 001-create-rag-spec
user: [user]
command: /sp.specify
labels: [rag, chatbot, spec]
links:
  spec: specs/001-create-rag-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-create-rag-spec/spec.md
  - specs/001-create-rag-spec/checklists/requirements.md
tests:
  []
---

## Prompt

Context: Use the constitution result as input. Produce a machine-readable spec that developers & infra can implement. Output required (JSON): { "spec_name": "detailed_spec", "features": [ { "id": "F1", "title": "Core Q&A", "description": "...", "inputs": "...", "outputs": "...", "api_endpoints": [...] }, { "id": "F2", "title": "Selected-text scoped answers", "description": "...", "inputs": ["selected_text", "user_question"], "behavior": "must only use selected_text as knowledge source", "outputs": "answer or 'no answer found' response" }, { "id": "F3", "title": "RAG pipeline", "description": "...", "vector_store": "Qdrant", "db": "Neon", "embedding_model": "Gemini or specified model", "retrieval_params": { "k": 5, "score_threshold": 0.7 } } ], "data_models": { "document": "...", "chunk": "...", "vector_meta": "..." }, "api_contracts": [ { "route": "/api/query", "method": "POST", "body": { "question": "string", "selectedText": "string|null", "contextHints": "optional" }, "response": { "answer": "string", "source_ids": ["..."], "used_selected_text": "bool", "confidence": "float" } } ], "retry_and_timeouts": { "external_api_timeout_s": 15, "retry_policy": "exponential_backoff" }, "observability": { "logs": "structured", "metrics": ["requests","latency","errors"], "tracing": "optional" }, "acceptance_tests": [ {"id":"AT1","desc":"Answer general question using RAG; sources returned; score>=0.6"}, {"id":"AT2","desc":"When selectedText provided, answer only from selectedText; never query broader corpus"} ], "env_snippet": "<include same .env block as in constitution>" } Extra: Specify which OpenAI / ChatKit SDK calls are used for agent orchestration vs. pure completion; specify how to pass GEMINI_API_KEY via .env to server and client (server uses it for backend agent calls; client uses restricted token or proxy).

## Response snapshot

Specification creation is complete.

- **Branch**: `001-create-rag-spec`
- **Specification File**: `specs/001-create-rag-spec/spec.md`
- **Checklist File**: `specs/001-create-rag-spec/checklists/requirements.md`

The specification has been created and validated against the quality checklist. All checks have passed. The project is ready for the next phase: planning. You can proceed with `/sp.plan`.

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