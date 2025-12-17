# Feature Specification: Integrated RAG Chatbot with Docusaurus Integration

**Feature Branch**: `001-create-rag-spec`
**Created**: 2025-12-10
**Status**: Draft
**Input**: User description: "Integrate the chatbot into Docusaurus UI: Embed OpenAI ChatKit widget as a React component in 'physical-ai-book' directory pages; use JS for text selection capture (window.getSelection()) and pass to backend via FastAPI API."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core Q&A (Priority: P1)

As a reader of the AI Humanoid Robotics book, I want to ask general questions about the book content using an embedded chat widget so that I can get quick and accurate answers without searching manually through the pages.

**Why this priority**: This is the primary function of the chatbot and delivers the most immediate value to the user by providing instant access to book knowledge.

**Independent Test**: Can be tested by asking a question that can be answered by the book's content and verifying the answer and sources, with the chat widget properly embedded in Docusaurus pages.

**Acceptance Scenarios**:

1. **Given** a user is viewing a Docusaurus page with the embedded chat widget, **When** they ask a general question (e.g., "What is a URDF model?"), **Then** the chatbot provides an answer derived from the book's content, along with the source document IDs.

---

### User Story 2 - Selected-text Scoped Answers (Priority: P2)

As a reader, I want to select specific text on a Docusaurus page and ask questions about it, so that I can get very specific answers based only on that context, without searching the entire book.

**Why this priority**: This provides a more focused and precise Q&A experience, allowing users to get answers from specific sections they're reading.

**Independent Test**: Can be tested by selecting text on a Docusaurus page, asking a question about that text, and verifying that the answer is generated using only the selected text without performing a broader vector search.

**Acceptance Scenarios**:

1. **Given** a user has selected text on a Docusaurus page using the text selection capture mechanism, **When** they ask a question about that text (e.g., "What does this paragraph say about services?"), **Then** the system bypasses vector retrieval and provides an answer using only the selected text, and the response indicates `used_selected_text: true`.
2. **Given** a user has selected text on a Docusaurus page, **When** they ask a question that cannot be answered by that text, **Then** the chatbot responds that the answer cannot be found in the provided text.
3. **Given** a user has selected a very short piece of text (<200 characters), **When** they ask a question, **Then** the system should give them an option to expand the context to include nearby paragraphs before answering.

---

### User Story 3 - Docusaurus ChatKit Integration (Priority: P1)

As a user browsing the AI Humanoid Robotics book, I want to see an OpenAI ChatKit widget embedded in the Docusaurus pages so that I can interact with the chatbot seamlessly within the reading experience.

**Why this priority**: This is the foundational integration that enables the entire user experience by embedding the chat functionality directly into the book pages.

**Independent Test**: Can be tested by verifying that the ChatKit widget is properly embedded in Docusaurus pages and can communicate with the backend API.

**Acceptance Scenarios**:

1. **Given** a user is viewing any page in the physical-ai-book Docusaurus site, **When** they load the page, **Then** the OpenAI ChatKit widget is visible and functional.
2. **Given** a user is interacting with the ChatKit widget, **When** they submit a question, **Then** the question is properly sent to the backend API and the response is displayed in the widget.

---

### Edge Cases

- What happens when the user's question is empty or nonsensical?
- How does the system handle a very long selected text? Is there a character limit (e.g., 10,000 characters)?
- What is the expected response when no relevant answer is found in the entire book for a general question?
- How are very similar but slightly different questions handled in terms of caching or retrieval?
- What happens when the backend API is temporarily unavailable?
- How does the system handle multiple simultaneous users or high traffic loads?
- What if the selected text spans multiple document sections or chapters?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a POST API endpoint at `/api/query` to accept user questions from the ChatKit widget.
- **FR-002**: The system MUST be able to answer general questions by searching the entire book's content using a RAG pipeline with OpenAI embeddings.
- **FR-003**: The system MUST be able to answer questions based on user-provided text selection captured via JavaScript `window.getSelection()` from Docusaurus pages.
- **FR-004**: When using selected text, the system MUST only use that text as the knowledge source for generating the answer, bypassing the vector retrieval process.
- **FR-005**: The API response MUST be a JSON object containing the answer, an array of source IDs, a boolean indicating if selected text was used, and a confidence score.
- **FR-006**: The system MUST use a vector store (Qdrant) for efficient similarity search of text chunks using OpenAI embeddings.
- **FR-007**: The system MUST use a relational database (Neon Postgres) for storing document and chunk metadata.
- **FR-008**: The Docusaurus pages in the 'physical-ai-book' directory MUST include a React component that embeds the OpenAI ChatKit widget.
- **FR-009**: The Docusaurus pages MUST include JavaScript code that captures selected text using `window.getSelection()` and passes it to the backend API.
- **FR-010**: The system MUST implement the RAG pipeline with OpenAI Agent SDK for agent orchestration workflows (e.g., clarify->retrieve->generate).
- **FR-011**: The system MUST use OpenAI ChatKit SDK for the UI widgets embedded in Docusaurus React components.
- **FR-012**: The system MUST parse Markdown content from the 'physical-ai-book' Docusaurus directory for ingestion into the RAG pipeline.
- **FR-013**: If the user-selected text is too short (e.g., <200 characters), the system SHOULD offer an option to expand the context to nearby paragraphs.

### Non-Functional Requirements

- **NFR-001 (Security)**: The `OPENAI_API_KEY` MUST be accessed server-side only. It MUST NOT be embedded in or exposed to any client-side applications.
- **NFR-002 (Security)**: The client application MUST interact with the OpenAI API via a proxied endpoint on the backend server.
- **NFR-003 (Reliability)**: The system MUST implement server-side rate-limiting on a per-IP and per-user token basis to prevent abuse.
- **NFR-004 (Reliability)**: The system MUST use a circuit-breaker pattern and exponential backoff for retries on external API calls with a timeout of 15 seconds.
- **NFR-005 (Performance)**: The system MUST achieve p95 latency of <5 seconds for `/api/query` endpoint and support 20 concurrent requests.
- **NFR-006 (Observability)**: The system MUST provide structured logs, metrics for requests/latency/errors, and optional tracing.
- **NFR-007 (Scalability)**: The system MUST be designed for serverless deployment with high availability and efficient scaling.

### Key Entities *(include if feature involves data)*

- **Document**: Represents a full document or a large, distinct section of the book. Key attributes include a unique ID, source URL or identifier, raw content, and a timestamp of the last update.
- **Chunk**: Represents a smaller, semantically coherent piece of a document that is suitable for vector embedding. It is linked to a parent document and contains its own content.
- **Vector Metadata**: Stored alongside the vector in Qdrant. It includes a rich set of attributes for provenance and filtering: `{doc_id, chapter, position, source_url, text_snippet}`. A mapping to this metadata will be persisted in Neon Postgres for complex queries and to ensure data integrity.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For general questions (AT1), 90% of answers should be accurate and relevant, with correct source attribution.
- **SC-002**: For questions on selected text (AT2), 99% of answers must be derived exclusively from the provided text.
- **SC-003**: The p95 latency for a response from the `/api/query` endpoint should be less than 5 seconds.
- **SC-004**: The system must be able to handle at least 20 concurrent requests without significant performance degradation.
- **SC-005**: 95% of users should successfully interact with the embedded ChatKit widget without technical issues.
- **SC-006**: The Docusaurus integration should maintain page load times within acceptable limits (under 3 seconds).