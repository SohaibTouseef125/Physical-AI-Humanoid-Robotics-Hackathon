# ADR-0002: Implementation Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-10
- **Feature:** Integrated RAG Chatbot
- **Context:** Establishing the technical architecture for the Integrated RAG Chatbot with Docusaurus integration, including the separation of concerns between frontend and backend, technology stack choices, and data flow patterns.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

Establish comprehensive implementation architecture with the following key components and patterns:
- Backend Architecture: FastAPI with OpenAI Agent SDK, Qdrant vector store, Neon Postgres metadata
- Frontend Architecture: React component with OpenAI ChatKit SDK embedded in Docusaurus pages
- Data Flow Pattern: Strict separation between selected-text mode (using only provided text) and general RAG mode (retrieval + generation)
- Security Pattern: API key proxying with server-side processing, no client-side exposure
- Deployment Architecture: Containerized backend with static hosting for Docusaurus frontend
- Testing Strategy: Unit, integration, and E2E testing with pytest and Playwright

## Consequences

### Positive

- Clear separation of concerns between frontend and backend components
- Scalable architecture with independent scaling capabilities for frontend and backend
- Secure handling of API keys with no client-side exposure
- Proper handling of the critical requirement for selected-text mode (only uses provided text)
- Well-defined testing strategy covering all layers of the application
- Technology choices provide good performance and developer experience

### Negative

- More complex architecture with multiple components to manage
- Requires coordination between frontend and backend teams
- Additional infrastructure costs for multiple services (Qdrant, Neon, backend hosting)
- More complex deployment and monitoring requirements
- Potential latency in cross-service communication

## Alternatives Considered

Alternative Architecture A: Monolithic approach with all functionality in a single application
- Why rejected: Would not allow independent scaling, harder to maintain, and doesn't align with modern architecture principles

Alternative Architecture B: Serverless functions for backend with static frontend
- Why rejected: While serverless is an option, containerized deployment provides better control over dependencies and longer-running operations required for RAG processing

Alternative Architecture C: Custom-built chat interface instead of OpenAI ChatKit
- Why rejected: Would require more development time and not provide the same quality of experience as the maintained OpenAI component

## References

- Feature Spec: specs/001-create-rag-spec/spec.md
- Implementation Plan: specs/001-create-rag-spec/plan.md
- Related ADRs: history/adr/0001-project-constitution.md
- Evaluator Evidence: specs/001-create-rag-spec/implementation-guide.md <!-- link to eval notes/PHR showing graders and outcomes -->
