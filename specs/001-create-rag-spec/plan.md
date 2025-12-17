# Implementation Plan: Integrated RAG Chatbot with Docusaurus Integration

**Branch**: `001-create-rag-spec` | **Date**: 2025-12-10 | **Spec**: [specs/001-create-rag-spec/spec.md](./spec.md)
**Input**: Feature specification from `/mnt/d/hackathon/AI_Humanoid_Robotics/specs/001-create-rag-spec/spec.md`

## Summary

This plan outlines the architecture and implementation for a RAG (Retrieval-Augmented Generation) chatbot for the AI Humanoid Robotics book. The chatbot will provide answers to general questions about the book's content and also answer questions scoped to user-selected text. The technical approach involves a FastAPI backend serving a REST API, using Qdrant for vector storage, Neon for metadata, and OpenAI Agent SDK for text generation. The frontend will be a React component embedding OpenAI ChatKit widget and text selection handler, integrated into the Docusaurus book pages.

## Technical Context

**Language/Version**: Python 3.12+, JavaScript/TypeScript for Docusaurus React components
**Primary Dependencies**: FastAPI, OpenAI Agent SDK, OpenAI ChatKit SDK, Qdrant-client, psycopg2-binary, Docusaurus
**Storage**: Qdrant Cloud (vector embeddings), Neon Serverless Postgres (document metadata)
**Testing**: `pytest` for backend, Jest for frontend components, Playwright for E2E Docusaurus integration tests
**Target Platform**: Web (Linux server deployment, Docusaurus book pages with JS embeddable client)
**Project Type**: Web Application (backend/frontend integration)
**Performance Goals**: p95 latency < 5 seconds for `/api/query`; support 20 concurrent requests.
**Constraints**: Selected-text answers must strictly use only the provided context. The `OPENAI_API_KEY` must remain server-side. Docusaurus integration must not significantly impact page load times.
**Scale/Scope**: The system should handle the entire book's content with efficient vector search and retrieval. Support for multiple simultaneous users browsing and interacting with the chatbot.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Contextual Retrieval**: Does the design ensure strict context adherence for selected-text queries?
- [x] **API-First Design**: Is all functionality exposed via a versioned and documented REST API?
- [x] **Scalability & Reliability**: Does the architecture use serverless-first principles and include reliability patterns like rate limiting and retries?
- [x] **Security by Design**: Is the `OPENAI_API_KEY` properly secured on the backend?
- [x] **Test-Driven Development (TDD)**: Does the plan account for writing tests before implementation?

## Project Structure

### Documentation (this feature)

```text
specs/001-create-rag-spec/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py
│   ├── config/
│   ├── models/
│   ├── services/
│   │   ├── rag_service.py
│   │   ├── embedding_service.py
│   │   ├── openai_agent_service.py
│   │   └── text_selection_service.py
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           └── query.py
│   └── utils/
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/

frontend/
├── src/
│   ├── components/
│   │   ├── ChatKitWidget.jsx
│   │   ├── TextSelectionHandler.js
│   │   └── FloatingChatButton.jsx
│   ├── services/
│   │   └── apiService.js
│   └── hooks/
│       └── useTextSelection.js
└── tests/
    ├── unit/
    └── integration/

physical-ai-book/
├── src/
│   ├── components/
│   │   └── EmbeddedChatKit.jsx  # Docusaurus React component
│   └── css/
│       └── chatkit-styles.css
├── static/
└── docusaurus.config.js
```

**Structure Decision**: The project is a web application with a clear separation between the backend API and the frontend embeddable widget. The `backend` directory will contain the FastAPI application with RAG services and OpenAI integration, and the `physical-ai-book` directory will contain the Docusaurus modifications to embed the chat functionality.

## Complexity Tracking

No violations of the constitution have been identified that require justification.
