---
id: 0002
title: Initialize RAG Chatbot Constitution
stage: constitution
date: 2025-12-10
surface: agent
model: Claude Sonnet 4.5
feature: none
branch: 001-create-rag-spec
user: Claude
command: /sp.constitution
labels: [constitution, rag, chatbot]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

Create a constitution for an Integrated RAG Chatbot project with the following requirements:
- Project name: Integrated RAG Chatbot (embedded in Docusaurus book UI)
- Short goal: Provide an in-book chatbot able to answer general book questions and to answer strictly from user-selected text when requested, integrated into Docusaurus pages in the 'physical-ai-book' directory
- Tech stack: OpenAI Agent SDK, OpenAI ChatKit SDK (for UI widgets), FastAPI, Neon Serverless Postgres, Qdrant Cloud Free Tier, Python 3.12+, Docker optional, Docusaurus for frontend embed (React components for ChatKit widget and text selection handler)

## Response snapshot

Created the initial constitution for the Integrated RAG Chatbot project at .specify/memory/constitution.md with the following core principles:
1. Contextual Retrieval - chatbot must accurately retrieve and synthesize information from book content, answering strictly from user-selected text when provided
2. API-First Design - all functionality exposed via well-defined RESTful APIs with versioning and documentation
3. Scalability & Reliability - designed for serverless deployment with high availability and robust data mechanisms
4. Security by Design - secure management of API keys and sensitive config via environment variables
5. Test-Driven Development (TDD) - strict adherence to TDD methodology with Red-Green-Refactor cycle

The constitution also includes additional constraints for technology stack adherence and serverless-first deployment, as well as development workflow requirements following Spec-Driven Development.

## Outcome

- ✅ Impact: Initial project constitution created with all required principles
- 🧪 Tests: none
- 📁 Files: Created .specify/memory/constitution.md with comprehensive governance structure
- 🔁 Next prompts: Update constitution with specific security configuration including API keys
- 🧠 Reflection: Constitution provides solid foundation for RAG chatbot development with clear principles

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Refine principles based on implementation feedback
