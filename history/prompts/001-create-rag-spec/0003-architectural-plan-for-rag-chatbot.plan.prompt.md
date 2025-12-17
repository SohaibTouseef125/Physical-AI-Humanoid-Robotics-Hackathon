---
id: 0003
title: Architectural Plan for RAG Chatbot
stage: plan
date: 2025-12-09
surface: agent
model: gemini
feature: 001-create-rag-spec
branch: 001-create-rag-spec
user: sohaib_357255
command: /sp.plan
labels: [architecture, rag, planning]
links:
  spec: ../../../../specs/001-create-rag-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-create-rag-spec/plan.md
  - specs/001-create-rag-spec/research.md
  - specs/001-create-rag-spec/data-model.md
  - specs/001-create-rag-spec/quickstart.md
  - specs/001-create-rag-spec/contracts/api.yaml
  - GEMINI.md
tests:
  []
---

## Prompt

/sp.plan

Context: Use previous outputs. Provide architecture sketch, section structure, research approach, quality validation, and decisions needing documentation. Return JSON:

{
  "spec_name": "plan",
  "architecture_sketch": {
    "diagram_text": "Frontend embed (JS widget) <-> FastAPI backend (RAG controller) <-> Qdrant (vectors) + Neon (metadata) + OpenAI Agents (Gemini) for generation",
    "components": [ "Frontend embed", "FastAPI RAG controller", "Embedding worker", "Qdrant cluster", "Neon Postgres", "Agent layer (OpenAI/ChatKit)", "Monitoring" ]
  },
  "sections": [
    {"id":"S1","title":"In-book embed & UI/UX","deliverables":["widget JS","selection handler","floating chat UI"]},
    {"id":"S2","title":"Backend API & Agent orchestration","deliverables":["FastAPI endpoints","agent workflow","auth middleware"]},
    {"id":"S3","title":"Ingestion & indexing","deliverables":["PDF/Markdown parser","chunker","embedding pipeline"]},
    {"id":"S4","title":"Testing & validation","deliverables":["unit tests","integration tests","acceptance tests"]},
    {"id":"S5","title":"Deployment","deliverables":["Dockerfile","infra IaC or instructions","secrets handling"] }
  ],
  "research_approach": "Experiment with chunk size (200-1000 tokens), embedding model choices (Gemini vs open-source), retrieval k and score thresholding. Run A/B tests for selected-text behavior.",
  "quality_validation": ["Unit tests for chunker","Integration test ensuring selected-text answers don't access other docs","E2E test simulating real user selection and QA"],
  "decisions_needing_doc": [
    {"decision":"selectedTextExpansion","options":["strict - never expand","expand-with-consent"],"tradeoffs":"strict ensures correctness; expansion increases recall but risks adding non-selected content"}
  ],
  "acceptance_criteria": [
    "Selected text mode must return 'used_selected_text=true' and show provenance",
    "RAG answers have acceptable fluency and source list"
  ],
  "env_snippet": "<same .env block>"
}

## Response snapshot

I have successfully executed the planning phase. I have created the implementation plan, research document, data model, quickstart guide, and the API contract. I also updated the agent's context and created this prompt history record.

## Outcome

- ✅ Impact: Created a comprehensive architectural plan and design artifacts for the RAG chatbot feature.
- 🧪 Tests: No tests were run during this planning phase.
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md, and contracts/api.yaml. Modified GEMINI.md.
- 🔁 Next prompts: /sp.tasks
- 🧠 Reflection: The planning phase was successful. The provided JSON input was detailed enough to generate a solid set of initial design documents. The separation of concerns into different markdown files (research, data-model) is a good practice.

## Evaluation notes (flywheel)

- Failure modes observed: The setup script noted multiple spec directories with the same prefix, which could cause issues later.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed with task generation based on the created plan.
