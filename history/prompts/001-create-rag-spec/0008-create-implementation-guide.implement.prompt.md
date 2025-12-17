---
id: 0008
title: Create Implementation Guide
stage: implement
date: 2025-12-10
surface: agent
model: Claude Sonnet 4.5
feature: 001-create-rag-spec
branch: 001-create-rag-spec
user: Claude
command: manual implementation guide creation
labels: [implementation, guide, code, backend, frontend, docusaurus]
links:
  spec: specs/001-create-rag-spec/spec.md
  plan: specs/001-create-rag-spec/plan.md
  tasks: specs/001-create-rag-spec/tasks.md
  adr: history/adr/0001-project-constitution.md
  pr: null
files:
 - specs/001-create-rag-spec/implementation-guide.md
tests:
 - backend/tests/test_query_endpoint.py
 - tests/e2e/docusaurus-chatkit.spec.js
---

## Prompt

Context: Provide developer-ready code snippets, infra commands, and deployment steps. Include Docusaurus-specific snippets for integration. Return a multi-part JSON with keys:

{

  "spec_name":"implement",

  "infra_commands": [

    "docker build -t rag-chatbot-backend .",

    "docker run --env-file .env -p 8000:8000 rag-chatbot-backend",

    "cd physical-ai-book && yarn install && yarn start  # For Docusaurus dev"

  ],

  "fastapi_examples": {

    "app_init": "python snippet (FastAPI app with /api/query route)",

    "query_handler": "python snippet showing: if selectedText provided -> build prompt that uses ONLY selectedText; else -> retrieve top-k from Qdrant then call agent generate; show sample code for Qdrant python client and Neon Postgres metadata store"

  },

  "embedding_worker": "snippet: chunker, call embeddings (OpenAI embedding model), upsert to Qdrant with metadata; parse Markdown from 'physical-ai-book/src/pages' or 'docs'",

  "frontend_snippet": "React snippet for Docusaurus: Custom component 'ChatbotWidget.js' using ChatKit SDK, text selection capture with window.getSelection(), POST to /api/query, show provenance and confidence",

  "ci_cd": "Sample GitHub Actions to run tests, build Docusaurus, and deploy backend image",

  "deployment_notes": "Secrets: use vault or platform secrets; never commit .env. Deploy Docusaurus to static host (e.g., Vercel/Netlify) with backend on serverless (e.g., AWS Lambda)",

  "tests_snippets": "pytest examples for AT1 and AT2; add Playwright/Cypress for Docusaurus UI tests"

}

Important implementation behavior to include in code comments:

- When selectedText present: do NOT call retrieval or query broader corpus; only build a generation prompt that states 'ONLY USE THE FOLLOWING TEXT AS SOURCE' and provide the selected text.

- If selectedText is empty or too short, return suggestion 'selected text too small; expand selection?' or fallback to retrieval only after explicit user consent.

- For Docusaurus: Add component to layout.js or specific pages; ensure CORS in FastAPI for client requests.

Also include the exact .env file content block at the bottom as an example (GEMINI_API_KEY=your_gemini_api_key_here  # Replace with actual

NEON_CONN=postgresql://neondb_owner:npg_uLyYzRiAJs29@ep-soft-fire-ahufep8y-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require

QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.WXow2ayrEUTwzMkeUNwDAakmB3OIsES31NAClds1hfA

QDRANT_CLUSTER_ENDPOINT=https://652cb2af-03a5-4e15-8c97-03ada89a9b5d.us-east4-0.gcp.cloud.qdrant.io

QDRANT_CLUSTER_ID=652cb2af-03a5-4e15-8c97-03ada89a9b5d).

## Response snapshot

Created comprehensive implementation guide for the Integrated RAG Chatbot with Docusaurus Integration. The guide includes:

1. Infrastructure commands for Docker build/run and Docusaurus development
2. Complete FastAPI application with proper CORS setup and query endpoint handling
3. RAG service implementation with logic to handle selectedText vs general queries
4. Embedding service with Markdown parsing, chunking, and vector storage
5. Docusaurus React component with text selection capture and ChatKit integration
6. CI/CD pipeline with testing and deployment workflows
7. Test snippets for both backend (pytest) and frontend (Playwright)
8. Proper environment configuration with security considerations

The implementation properly handles the critical requirement that when selectedText is provided, the system uses ONLY that text for generation without calling retrieval or querying the broader corpus.

## Outcome

- ✅ Impact: Complete implementation guide with all required code snippets
- 🧪 Tests: Backend and frontend test examples included for AT1 and AT2
- 📁 Files: Created implementation-guide.md with comprehensive code examples
- 🔁 Next prompts: Ready for development implementation
- 🧠 Reflection: Guide addresses all requirements with security and architecture best practices

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin development with Phase 1 tasks