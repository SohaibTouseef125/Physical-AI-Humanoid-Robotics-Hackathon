---
id: 0005
title: Update Spec For Docusaurus Integration
stage: spec
date: 2025-12-10
surface: agent
model: Claude Sonnet 4.5
feature: 001-create-rag-spec
branch: 001-create-rag-spec
user: Claude
command: /sp.specify
labels: [spec, rag, docusaurus, chatbot, integration]
links:
  spec: specs/001-create-rag-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-create-rag-spec/spec.md
 - specs/001-create-rag-spec/checklists/requirements.md
tests:
 - none
---

## Prompt

Integrate the chatbot into Docusaurus UI: Embed OpenAI ChatKit widget as a React component in 'physical-ai-book' directory pages; use JS for text selection capture (window.getSelection()) and pass to backend via FastAPI API.

Output required (JSON):
{
  "spec_name": "detailed_spec",
  "features": [
    { "id": "F1", "title": "Core Q&A", "description": "...", "inputs": "...", "outputs": "...", "api_endpoints": [...] },
    { "id": "F2", "title": "Selected-text scoped answers", "description": "...", "inputs": ["selected_text", "user_question"], "behavior": "must only use selected_text as knowledge source; capture via JS in Docusaurus", "outputs": "answer or 'no answer found' response" },
    { "id": "F3", "title": "RAG pipeline", "description": "...", "vector_store": "Qdrant", "db": "Neon", "embedding_model": "OpenAI embeddings or specified model", "retrieval_params": { "k": 5, "score_threshold": 0.7 }, "ingestion": "Parse Markdown from 'physical-ai-book' Docusaurus directory" }
  ],
  "data_models": { "document": "...", "chunk": "...", "vector_meta": "..." },
  "api_contracts": [
     { "route": "/api/query", "method": "POST", "body": { "question": "string", "selectedText": "string|null", "contextHints": "optional" }, "response": { "answer": "string", "source_ids": ["..."], "used_selected_text": "bool", "confidence": "float" } }
  ],
  "retry_and_timeouts": { "external_api_timeout_s": 15, "retry_policy": "exponential_backoff" },
  "observability": { "logs": "structured", "metrics": ["requests","latency","errors"], "tracing": "optional" },
  "acceptance_tests": [
    {"id":"AT1","desc":"Answer general question using RAG; sources returned; score>=0.6"},
    {"id":"AT2","desc":"When selectedText provided via Docusaurus JS, answer only from selectedText; never query broader corpus"}
  ],
  "env_snippet": "<include same .env block as in constitution>"
}

Extra: Specify OpenAI Agent SDK calls for agent orchestration (e.g., workflows for clarify->retrieve->generate) vs. pure completion; specify OpenAI ChatKit SDK for UI widgets embedded in Docusaurus React components. Specify how to pass OPENAI_API_KEY via .env to server (for backend agent calls) and client (restricted token/proxy for ChatKit in Docusaurus). Use FastAPI for all backend endpoints; include Docusaurus build steps for integration.

## Response snapshot

Updated the RAG Chatbot specification to include detailed requirements for Docusaurus integration with OpenAI ChatKit widget. The updated specification now includes:

- User Story 1: Core Q&A with embedded chat widget
- User Story 2: Selected-text scoped answers with text selection capture
- User Story 3: Docusaurus ChatKit integration
- Updated functional requirements including OpenAI Agent SDK, ChatKit SDK, and Markdown parsing
- Updated non-functional requirements with specific timeout and performance metrics
- Updated success criteria with measurable outcomes

The specification now properly reflects the requirements for embedding the OpenAI ChatKit widget in Docusaurus pages, capturing text selection via JavaScript, and implementing the RAG pipeline with OpenAI technologies.

## Outcome

- ✅ Impact: Updated specification with detailed Docusaurus integration requirements
- 🧪 Tests: none
- 📁 Files: Updated specs/001-create-rag-spec/spec.md and checklists/requirements.md
- 🔁 Next prompts: Proceed to planning phase with /sp.plan
- 🧠 Reflection: Specification now comprehensively covers all integration requirements

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin planning with updated specification