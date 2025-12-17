# Quickstart Guide: Integrated RAG Chatbot with Docusaurus Integration

**Date**: 2025-12-10
**Feature**: Integrated RAG Chatbot with Docusaurus Integration
**Branch**: 001-create-rag-spec

## Overview

This guide provides the essential information to get the Integrated RAG Chatbot up and running quickly. It covers environment setup, dependencies, and initial configuration.

## Prerequisites

- Python 3.12+
- Node.js 18+ (for Docusaurus)
- Access to OpenAI API (API key)
- Qdrant Cloud account
- Neon Serverless Postgres account

## Environment Setup

### Backend (FastAPI)

1. Create a virtual environment:
```bash
cd backend
python -m venv rag_env
source rag_env/bin/activate  # On Windows: rag_env\Scripts\activate
```

2. Install dependencies:
```bash
pip install fastapi uvicorn openai openai-agent qdrant-client psycopg2-binary python-dotenv pytest pytest-asyncio httpx
```

3. Create `.env` file with the following configuration:
```
OPENAI_API_KEY=your_openai_api_key_here  # Replace with actual OpenAI API key
NEON_CONN="postgresql://neondb_owner:npg_uLyYzRiAJs29@ep-soft-fire-ahufep8y-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.WXow2ayrEUTwz
QDRANT_HOST=your-qdrant-cluster-url
```

### Frontend (Docusaurus Integration)

1. Navigate to the Docusaurus directory:
```bash
cd physical-ai-book
```

2. Install dependencies:
```bash
npm install @openai/chatkit-react
```

## Running the Application

### Backend

1. Start the FastAPI server:
```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

2. The API will be available at `http://localhost:8000`
3. API documentation available at `http://localhost:8000/docs`

### Docusaurus Integration

1. Start the Docusaurus development server:
```bash
cd physical-ai-book
npm start
```

2. The Docusaurus site will be available at `http://localhost:3000`

## API Endpoints

### Query Endpoint
- **URL**: `/api/query`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body**:
```json
{
  "question": "string",
  "selectedText": "string | null",
  "contextHints": "object | optional"
}
```

**Response**:
```json
{
  "answer": "string",
  "source_ids": ["string"],
  "used_selected_text": "boolean",
  "confidence": "float"
}
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/unit/ -v
pytest tests/integration/ -v
```

### Frontend Tests
```bash
cd physical-ai-book
npm test
```

## Configuration

### OpenAI Settings
- Embedding model: `text-embedding-3-small` (default)
- Generation model: `gpt-4-turbo` (default)
- Temperature: 0.7 (default)

### Qdrant Settings
- Collection name: `documents`
- Vector size: 1536 (for OpenAI embeddings)
- Distance metric: Cosine

### Retrieval Parameters
- Top-k retrieval: 5
- Score threshold: 0.7
- Context expansion: enabled for <200 character selections (with user consent)

## Key Components

### Backend Services
- `RAGService`: Main orchestration for retrieval and generation
- `EmbeddingService`: Handles document embedding and storage
- `OpenAIAgentService`: Manages OpenAI API interactions
- `TextSelectionService`: Processes user-provided text selections

### Frontend Components
- `EmbeddedChatKit`: React component for Docusaurus integration
- `TextSelectionHandler`: Captures selected text using `window.getSelection()`
- `FloatingChatButton`: Provides easy access to the chat interface

## Troubleshooting

### Common Issues

1. **API Key Issues**: Ensure `OPENAI_API_KEY` is correctly set in the environment
2. **Qdrant Connection**: Verify Qdrant host and API key are correct
3. **Neon Connection**: Check connection string format and credentials
4. **Docusaurus Integration**: Verify the React component is properly imported and rendered

### Performance Tips
- Use async endpoints for better concurrency
- Implement caching for frequently asked questions
- Monitor vector search performance and adjust retrieval parameters as needed
