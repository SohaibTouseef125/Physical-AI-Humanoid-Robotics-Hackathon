# RAG Chatbot for AI Humanoid Robotics Book

A Retrieval-Augmented Generation (RAG) chatbot that allows users to ask questions about the AI Humanoid Robotics book content. The system supports both general questions and questions scoped to user-selected text.

## Features

- **General Q&A**: Ask questions about the entire book content
- **Selected-Text Q&A**: Ask questions specifically about selected text on the page
- **Source Attribution**: Provides sources for generated answers
- **Confidence Scoring**: Indicates the model's confidence in the response
- **Embeddable Widget**: JavaScript widget that can be added to any web page

## Architecture

- **Backend**: FastAPI application with `/api/query` endpoint
- **Vector Store**: Qdrant for efficient similarity search of text chunks
- **Metadata Store**: Neon Postgres for document and chunk metadata
- **AI Model**: Google Gemini for text generation and embeddings
- **Frontend**: JavaScript widget with text selection capture

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.12+
- Node.js 18+ (for frontend development)

### Environment Setup

1. Copy the environment file:
   ```bash
   cp .env.example .env
   ```

2. Update the `.env` file with your actual API keys and connection strings:
   - `GEMINI_API_KEY`: Your Google Gemini API key
   - `QDRANT_URL`: Your Qdrant cluster endpoint
   - `QDRANT_API_KEY`: Your Qdrant API key
   - `NEON_DATABASE_URL`: Your Neon Postgres connection string

### Running with Docker Compose

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`.

### Running Locally

1. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Start the backend:
   ```bash
   uvicorn src.main:app --reload
   ```

## API Usageuv

### Query Endpoint

```
POST /api/query
```

**Request Body:**
```json
{
  "question": "What is a humanoid robot?",
  "selected_text": "Optional text selected by the user"
}
```

**Response:**
```json
{
  "answer": "The generated answer",
  "sources": ["source1", "source2"],
  "used_selected_text": true,
  "confidence_score": 0.85
}
```

## Frontend Integration

To embed the chat widget on your webpage:

```html
<script src="path/to/rag-chat-widget.js" data-api-base-url="http://localhost:8000" defer></script>
```

## Development

### Running Tests

Backend tests:
```bash
cd backend
python -m pytest tests/ -v
```

### Project Structure

```
backend/
├── src/
│   ├── main.py          # FastAPI application
│   ├── api/             # API routes
│   ├── services/        # Business logic services
│   └── models/          # Data models
└── tests/               # Test files

frontend/
├── src/
│   └── rag-chat-widget.js  # Embeddable chat widget
└── demo.html            # Demo page

specs/
└── 001-create-rag-spec/ # Specification documents
```

## Security Notes

- The `GEMINI_API_KEY` is only accessible server-side
- Client requests are proxied through the backend
- Never expose API keys in client-side code

## Deployment

The application is designed for containerized deployment. Use the provided Dockerfile and docker-compose.yml for production deployment.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request