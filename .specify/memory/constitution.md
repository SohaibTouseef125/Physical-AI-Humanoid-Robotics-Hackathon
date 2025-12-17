<!-- Sync Impact Report
Version change: 0.0.2 → 0.1.0 (project scope and technology stack update)
List of modified principles:
- Security by Design: Updated to use GEMINI_API_KEY instead of OPENAI_API_KEY
- Added new principle: Cost-Efficiency using free tools
- Added new principle: AI-Native Textbook Integration
- Added new principle: Physical AI & Humanoid Robotics Focus
Added sections:
- Bonus Implementation Requirements section
- Physical AI & Robotics Focus section
Removed sections: N/A
Templates requiring updates:
- .specify/templates/plan-template.md: ✅ updated
- .specify/templates/spec-template.md: ✅ updated
- .specify/templates/tasks-template.md: ✅ updated
- .specify/templates/commands/sp.adr.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.analyze.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.clarify.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.checklist.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.constitution.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.implement.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.plan.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.phr.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.specify.md: ⚠ pending (file not found)
- .specify/templates/commands/sp.tasks.md: ⚠ pending (file not found)
Follow-up TODOs: N/A
-->
# AI-Native Textbook on Physical AI & Humanoid Robotics with Integrated RAG Chatbot Constitution

## Core Principles

### I. Contextual Retrieval
The RAG chatbot MUST accurately retrieve and synthesize information from the AI textbook content on Physical AI & Humanoid Robotics. When user-selected text is provided, the chatbot MUST answer *strictly* from that selected text, ensuring responses are grounded in the book content.

### II. API-First Design
All chatbot functionality MUST be exposed via well-defined RESTful APIs to enable seamless integration with the Docusaurus frontend. API contracts MUST be versioned and documented. The backend architecture MUST be deployable (e.g., Vercel or similar) while maintaining clean separation of concerns.

### III. Scalability & Reliability
The backend architecture MUST be designed for serverless deployment, ensuring high availability, fault tolerance, and efficient scaling under varying loads. Data storage and retrieval mechanisms MUST be robust using either Neon Postgres or Qdrant Cloud as appropriate for the data type.

### IV. Security by Design
API keys and sensitive configuration MUST be managed securely via environment variables (e.g., `.env`, secrets management systems). All external interactions MUST employ secure communication protocols. Data privacy principles MUST be upheld, minimizing user data retention. The following .env configuration MUST be used:

GEMINI_API_KEY=your_gemini_api_key_here  # Replace with actual Gemini API key
NEON_CONN="postgresql://neondb_owner:npg_uLyYzRiAJs29@ep-soft-fire-ahufep8y-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.WXow2ayrEUTwz

### V. Test-Driven Development (TDD)
All new features and bug fixes MUST adhere to a strict TDD methodology, ensuring tests are written and fail before implementation. The Red-Green-Refactor cycle MUST be strictly enforced. RAG functionality MUST be tested to verify answers accurately reflect book content and selected text.

## Additional Constraints

### Technology Stack Adherence
All backend development MUST use Python 3.12+ and FastAPI/UV for the RAG backend. Data persistence MUST use Neon Serverless Postgres or Qdrant Cloud (free tier). Frontend MUST be Docusaurus for the textbook, with chatbot embedded as an interactive component. AI processing MUST use Gemini API for all LLM interactions.

### Serverless-First Deployment
The entire application architecture MUST prioritize serverless solutions for backend and deployment, optimizing for cost-efficiency and operational simplicity. The textbook frontend MUST be deployable via GitHub Pages while ensuring the chatbot API is separately deployable.

### Cost-Efficiency Focus
The project MUST utilize free tools and services wherever possible: Gemini API, Qdrant Free Tier, Neon Serverless, GitHub Pages. No paid APIs beyond GEMINI_API_KEY should be used to maintain cost efficiency for the hackathon submission.

### AI-Native Textbook Integration
The textbook MUST be AI-native with beautiful UI and interactive components. Content MUST be in Docusaurus Markdown format. The RAG chatbot MUST be seamlessly embedded into the Docusaurus frontend for an integrated user experience.

### Physical AI & Humanoid Robotics Focus
All content and functionality MUST focus on Physical AI and Humanoid Robotics topics. The RAG system MUST be specifically tuned to answer questions about these domains from the textbook content.

## Development Workflow

### Spec-Driven Development (SDD)
All development phases, from conception to implementation, MUST follow the SDD workflow as defined by `/sp.constitution`, `/sp.specify`, `/sp.clarify`, `/sp.plan`, `/sp.tasks`, and `/sp.implement` commands.

### Code Quality
Code MUST be clean, maintainable, well-documented (where logic is not self-evident), and adhere to Python's PEP 8 standards. Linting and formatting tools MUST be configured and enforced. All code MUST be testable and include appropriate unit and integration tests.

### Bonus Implementation Requirements
Implementation SHOULD prioritize authentication (using better-auth.com), personalization features, and translation capabilities for extra points. Subagents and agent skills SHOULD be incorporated where appropriate for bonus points.

## Governance

This constitution document supersedes all other project practices and guidelines. Amendments to this constitution MUST be proposed via a pull request, documented with rationale, and approved by core contributors. The constitution's version MUST adhere to semantic versioning (MAJOR.MINOR.PATCH). All pull requests and code reviews MUST verify compliance with these principles. Justification is required for any deviations from established complexity guidelines.

**Version**: 0.1.0 | **Ratified**: 2025-12-09 | **Last Amended**: 2025-12-11
****