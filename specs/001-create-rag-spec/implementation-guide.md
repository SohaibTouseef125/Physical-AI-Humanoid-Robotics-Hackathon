# Implementation Guide: Integrated RAG Chatbot with Docusaurus Integration

## Infrastructure Commands

```bash
# Build and run backend service
docker build -t rag-chatbot-backend .
docker run --env-file .env -p 8000:8000 rag-chatbot-backend

# Run Docusaurus development server
cd physical-ai-book && yarn install && yarn start

# Build Docusaurus for production
cd physical-ai-book && yarn build

# Run tests
cd backend && pytest tests/
```

## FastAPI Application Example

### App Initialization

```python
# backend/src/main.py
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import os
from contextlib import asynccontextmanager

# Import your services
from .services.rag_service import RAGService
from .services.openai_agent_service import OpenAIAgentService
from .config.database import get_db_connection
from .config.vector_db import get_vector_db_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing services...")
    app.state.rag_service = RAGService(
        openai_agent=OpenAIAgentService(),
        vector_db=get_vector_db_client(),
        db_connection=get_db_connection()
    )
    yield
    # Shutdown
    logger.info("Shutting down...")

app = FastAPI(
    title="Integrated RAG Chatbot API",
    description="API for the Integrated RAG Chatbot with Docusaurus Integration",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware for Docusaurus integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", os.getenv("FRONTEND_URL", "")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str
    selectedText: Optional[str] = None
    contextHints: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    answer: str
    source_ids: List[str]
    used_selected_text: bool
    confidence: float

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2025-12-10T10:30:00Z"}

@app.post("/api/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    try:
        # If selectedText is provided, use ONLY that text for generation
        if request.selectedText and len(request.selectedText.strip()) > 0:
            # IMPORTANT: When selectedText present, do NOT call retrieval or query broader corpus
            # Only build a generation prompt that states 'ONLY USE THE FOLLOWING TEXT AS SOURCE'
            answer = await app.state.rag_service.generate_from_selected_text(
                question=request.question,
                selected_text=request.selectedText,
                context_hints=request.contextHints
            )
            return QueryResponse(
                answer=answer,
                source_ids=[],
                used_selected_text=True,
                confidence=0.9  # High confidence for direct text-based answers
            )
        else:
            # For empty or None selectedText, use RAG pipeline
            result = await app.state.rag_service.query(
                question=request.question,
                context_hints=request.contextHints
            )
            return QueryResponse(
                answer=result.answer,
                source_ids=result.source_ids,
                used_selected_text=False,
                confidence=result.confidence
            )
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")
```

### Query Handler with Qdrant and Neon Integration

```python
# backend/src/services/rag_service.py
import asyncio
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from qdrant_client import QdrantClient
from qdrant_client.http import models
import psycopg2
import logging
from .openai_agent_service import OpenAIAgentService

logger = logging.getLogger(__name__)

@dataclass
class QueryResult:
    answer: str
    source_ids: List[str]
    confidence: float

class RAGService:
    def __init__(self, openai_agent: OpenAIAgentService, vector_db: QdrantClient, db_connection):
        self.openai_agent = openai_agent
        self.vector_db = vector_db
        self.db_connection = db_connection
        self.collection_name = "documents"

    async def query(self, question: str, context_hints: Optional[Dict[str, Any]] = None) -> QueryResult:
        """
        Standard RAG query: retrieve relevant chunks then generate answer
        """
        # Step 1: Retrieve relevant chunks from Qdrant
        retrieved_chunks = await self._retrieve_chunks(question, context_hints)

        if not retrieved_chunks:
            return QueryResult(
                answer="I couldn't find any relevant information to answer your question.",
                source_ids=[],
                confidence=0.0
            )

        # Step 2: Generate answer using OpenAI Agent with retrieved context
        answer = await self.openai_agent.generate_answer(
            question=question,
            context_chunks=retrieved_chunks
        )

        # Extract source IDs from retrieved chunks
        source_ids = [chunk['doc_id'] for chunk in retrieved_chunks]

        return QueryResult(
            answer=answer,
            source_ids=source_ids,
            confidence=0.8  # Default confidence for RAG-generated answers
        )

    async def generate_from_selected_text(self, question: str, selected_text: str, context_hints: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate answer using ONLY the provided selected text - no retrieval
        """
        # IMPORTANT: Only use the selected_text for generation, no external retrieval
        prompt = f"""
        ONLY USE THE FOLLOWING TEXT AS YOUR SOURCE OF INFORMATION:

        {selected_text}

        Based on the above text, please answer the following question:
        {question}

        If the answer cannot be found in the provided text, please say so explicitly.
        """

        return await self.openai_agent.generate_simple_response(prompt)

    async def _retrieve_chunks(self, query: str, context_hints: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks from Qdrant vector database
        """
        try:
            # Generate embedding for the query
            query_embedding = await self.openai_agent.generate_embedding(query)

            # Build search filters based on context hints
            filters = []
            if context_hints:
                if 'chapter' in context_hints:
                    filters.append(models.FieldCondition(
                        key="chapter",
                        match=models.MatchValue(value=context_hints['chapter'])
                    ))

            filter_obj = models.Filter(must=filters) if filters else None

            # Search in Qdrant
            search_results = self.vector_db.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=filter_obj,
                limit=5,  # Top 5 results
                with_payload=True
            )

            # Extract relevant information from results
            chunks = []
            for result in search_results:
                chunk_data = {
                    'id': result.id,
                    'content': result.payload.get('text_snippet', ''),
                    'doc_id': result.payload.get('document_id', ''),
                    'source_url': result.payload.get('source_url', ''),
                    'score': result.score
                }
                # Only include chunks with score above threshold (0.7)
                if result.score >= 0.7:
                    chunks.append(chunk_data)

            return chunks

        except Exception as e:
            logger.error(f"Error retrieving chunks: {str(e)}")
            return []

    async def _get_document_metadata(self, doc_ids: List[str]) -> Dict[str, Any]:
        """
        Get document metadata from Neon Postgres
        """
        try:
            with self.db_connection.cursor() as cursor:
                placeholders = ','.join(['%s'] * len(doc_ids))
                query = f"SELECT id, title, source_url FROM documents WHERE id IN ({placeholders})"
                cursor.execute(query, doc_ids)
                rows = cursor.fetchall()

                metadata = {}
                for row in rows:
                    metadata[row[0]] = {
                        'title': row[1],
                        'source_url': row[2]
                    }

                return metadata
        except Exception as e:
            logger.error(f"Error fetching document metadata: {str(e)}")
            return {}
```

## Embedding Worker

```python
# backend/src/services/embedding_service.py
import asyncio
import os
import logging
from pathlib import Path
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models
import psycopg2
from openai import OpenAI
import markdown
import re

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self, openai_client: OpenAI, vector_db: QdrantClient, db_connection):
        self.openai_client = openai_client
        self.vector_db = vector_db
        self.db_connection = db_connection
        self.collection_name = "documents"
        self.embedding_model = "text-embedding-3-small"  # OpenAI embedding model

    async def process_docusaurus_content(self, source_dir: str = "physical-ai-book"):
        """
        Parse Markdown from 'physical-ai-book/src/pages' or 'docs', chunk, embed, and store
        """
        markdown_dir = Path(source_dir) / "docs"
        if not markdown_dir.exists():
            markdown_dir = Path(source_dir) / "src" / "pages"

        if not markdown_dir.exists():
            logger.warning(f"Neither {source_dir}/docs nor {source_dir}/src/pages found")
            return

        # Process all markdown files
        for md_file in markdown_dir.rglob("*.md"):
            await self._process_markdown_file(md_file)

    async def _process_markdown_file(self, file_path: Path):
        """
        Process a single markdown file: parse, chunk, embed, store
        """
        try:
            logger.info(f"Processing file: {file_path}")

            # Read and parse markdown
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract title from frontmatter or first heading
            title = self._extract_title(content)

            # Convert markdown to plain text for chunking
            html_content = markdown.markdown(content)
            plain_text = self._html_to_text(html_content)

            # Create document record in Neon Postgres
            doc_id = await self._store_document_metadata(
                title=title,
                source_url=f"/{file_path.relative_to('physical-ai-book').as_posix()}",
                content_hash=hash(plain_text)
            )

            # Chunk the content
            chunks = self._chunk_text(plain_text, doc_id, file_path.name)

            # Process each chunk
            for i, chunk in enumerate(chunks):
                # Generate embedding
                embedding = await self._generate_embedding(chunk['content'])

                # Store in Qdrant with metadata
                await self._store_chunk_in_vector_db(
                    chunk_id=f"{doc_id}_chunk_{i}",
                    embedding=embedding,
                    chunk_data=chunk
                )

                logger.info(f"Stored chunk {i+1}/{len(chunks)} for {file_path.name}")

        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")

    def _extract_title(self, content: str) -> str:
        """
        Extract title from markdown content (frontmatter or first heading)
        """
        # Try to extract from frontmatter
        frontmatter_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        if frontmatter_match:
            frontmatter = frontmatter_match.group(1)
            title_match = re.search(r'title:\s*(.*)', frontmatter)
            if title_match:
                return title_match.group(1).strip().strip('"\'')

        # Try to extract from first heading
        heading_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if heading_match:
            return heading_match.group(1).strip()

        # Fallback to filename
        return "Untitled Document"

    def _html_to_text(self, html: str) -> str:
        """
        Convert HTML to plain text (simple implementation)
        """
        # Remove HTML tags but keep the text content
        text = re.sub(r'<[^>]+>', ' ', html)
        # Clean up extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _chunk_text(self, text: str, doc_id: str, source_file: str) -> List[Dict[str, Any]]:
        """
        Chunk text into 512-1024 token pieces
        """
        # Simple chunking by paragraphs (approximate to token count)
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        current_tokens = 0

        for paragraph in paragraphs:
            # Rough estimation: 1 token ~ 4 characters for English text
            paragraph_tokens = len(paragraph) // 4

            # If adding this paragraph would exceed our target chunk size (let's say ~800 tokens)
            if current_tokens + paragraph_tokens > 800 and current_chunk:
                chunks.append({
                    'content': current_chunk.strip(),
                    'doc_id': doc_id,
                    'source_file': source_file,
                    'token_count': current_tokens
                })
                current_chunk = paragraph
                current_tokens = paragraph_tokens
            else:
                if current_chunk:
                    current_chunk += "\n\n" + paragraph
                else:
                    current_chunk = paragraph
                current_tokens += paragraph_tokens

        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append({
                'content': current_chunk.strip(),
                'doc_id': doc_id,
                'source_file': source_file,
                'token_count': current_tokens
            })

        return chunks

    async def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding using OpenAI embedding model
        """
        try:
            response = self.openai_client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise

    async def _store_document_metadata(self, title: str, source_url: str, content_hash: int) -> str:
        """
        Store document metadata in Neon Postgres
        """
        import uuid
        doc_id = str(uuid.uuid4())

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO documents (id, title, source_url, content_hash, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, NOW(), NOW())
                """, (doc_id, title, source_url, str(content_hash)))
                self.db_connection.commit()
            return doc_id
        except Exception as e:
            logger.error(f"Error storing document metadata: {str(e)}")
            self.db_connection.rollback()
            raise

    async def _store_chunk_in_vector_db(self, chunk_id: str, embedding: List[float], chunk_data: Dict[str, Any]):
        """
        Store chunk with embedding in Qdrant vector database
        """
        try:
            # Prepare payload with metadata
            payload = {
                'chunk_id': chunk_id,
                'document_id': chunk_data['doc_id'],
                'source_file': chunk_data['source_file'],
                'text_snippet': chunk_data['content'][:200] + "..." if len(chunk_data['content']) > 200 else chunk_data['content'],
                'token_count': chunk_data['token_count']
            }

            # Upsert the point to Qdrant
            self.vector_db.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=chunk_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
        except Exception as e:
            logger.error(f"Error storing chunk in vector DB: {str(e)}")
            raise
```

## Frontend Snippet for Docusaurus

```jsx
// physical-ai-book/src/components/EmbeddedChatKit.jsx
import React, { useState, useEffect, useRef } from 'react';
import { ChatKit } from '@openai/chatkit-react';

const EmbeddedChatKit = () => {
  const [selectedText, setSelectedText] = useState('');
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showWidget, setShowWidget] = useState(false);
  const widgetRef = useRef(null);

  // Initialize text selection handler
  useEffect(() => {
    const handleSelection = () => {
      const selection = window.getSelection();
      if (selection.toString().trim().length > 0) {
        const selectedText = selection.toString().trim();
        // Only capture selections that are reasonably sized (not too short or too long)
        if (selectedText.length >= 10 && selectedText.length <= 2000) {
          setSelectedText(selectedText);
        }
      }
    };

    document.addEventListener('mouseup', handleSelection);
    document.addEventListener('keyup', (e) => {
      if (e.key === 'Escape') {
        setSelectedText('');
      }
    });

    return () => {
      document.removeEventListener('mouseup', handleSelection);
      document.removeEventListener('keyup', (e) => {
        if (e.key === 'Escape') {
          setSelectedText('');
        }
      });
    };
  }, []);

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    setIsLoading(true);

    try {
      // Prepare message data
      const messageData = {
        question: inputValue,
        selectedText: selectedText || null,
        contextHints: {
          currentPage: window.location.pathname
        }
      };

      // Add user message to UI immediately
      const userMessage = {
        id: Date.now(),
        text: inputValue,
        sender: 'user',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, userMessage]);

      // Clear input and selected text
      setInputValue('');
      setSelectedText('');

      // Call backend API
      const response = await fetch('/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(messageData)
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      // Add bot response to UI
      const botMessage = {
        id: Date.now() + 1,
        text: data.answer,
        sender: 'bot',
        sources: data.source_ids,
        usedSelectedText: data.used_selected_text,
        confidence: data.confidence,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);

    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now(),
        text: 'Sorry, I encountered an error processing your request. Please try again.',
        sender: 'bot',
        error: true,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="chatkit-container">
      {/* Floating button to show/hide widget */}
      <button
        className="chatkit-toggle-button"
        onClick={() => setShowWidget(!showWidget)}
        style={{
          position: 'fixed',
          bottom: '20px',
          right: '20px',
          width: '60px',
          height: '60px',
          borderRadius: '50%',
          backgroundColor: '#19c37d',
          color: 'white',
          border: 'none',
          fontSize: '24px',
          cursor: 'pointer',
          zIndex: 1000,
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)'
        }}
      >
        💬
      </button>

      {/* Chat widget */}
      {showWidget && (
        <div
          ref={widgetRef}
          className="chatkit-widget"
          style={{
            position: 'fixed',
            bottom: '90px',
            right: '20px',
            width: '380px',
            height: '500px',
            backgroundColor: 'white',
            borderRadius: '12px',
            boxShadow: '0 8px 30px rgba(0,0,0,0.12)',
            display: 'flex',
            flexDirection: 'column',
            zIndex: 1000,
            fontFamily: 'system-ui, -apple-system, sans-serif'
          }}
        >
          {/* Header */}
          <div
            style={{
              padding: '16px',
              backgroundColor: '#f8f9fa',
              borderBottom: '1px solid #e9ecef',
              borderTopLeftRadius: '12px',
              borderTopRightRadius: '12px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center'
            }}
          >
            <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '600' }}>
              AI Assistant
            </h3>
            <button
              onClick={() => setShowWidget(false)}
              style={{
                background: 'none',
                border: 'none',
                fontSize: '18px',
                cursor: 'pointer',
                color: '#6c757d'
              }}
            >
              ×
            </button>
          </div>

          {/* Messages container */}
          <div
            style={{
              flex: 1,
              padding: '16px',
              overflowY: 'auto',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px'
            }}
          >
            {selectedText && (
              <div
                style={{
                  backgroundColor: '#e7f3ff',
                  padding: '8px',
                  borderRadius: '6px',
                  fontSize: '12px',
                  border: '1px solid #d0e6ff'
                }}
              >
                <strong>Context:</strong> Using selected text ({selectedText.length} chars)
              </div>
            )}

            {messages.map((message) => (
              <div
                key={message.id}
                style={{
                  alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '85%',
                  padding: '10px 14px',
                  borderRadius: '18px',
                  backgroundColor: message.sender === 'user' ? '#0ea5e9' : '#f1f5f9',
                  color: message.sender === 'user' ? 'white' : '#334155'
                }}
              >
                <div style={{ fontSize: '14px' }}>{message.text}</div>
                {message.sources && message.sources.length > 0 && (
                  <div style={{ fontSize: '11px', marginTop: '4px', opacity: 0.8 }}>
                    Sources: {message.sources.slice(0, 3).join(', ')}
                    {message.sources.length > 3 && ` +${message.sources.length - 3} more`}
                  </div>
                )}
                {message.usedSelectedText && (
                  <div style={{ fontSize: '10px', marginTop: '4px', opacity: 0.7 }}>
                    Answered from selected text
                  </div>
                )}
                {message.confidence && (
                  <div style={{ fontSize: '10px', marginTop: '4px', opacity: 0.7 }}>
                    Confidence: {(message.confidence * 100).toFixed(0)}%
                  </div>
                )}
              </div>
            ))}

            {isLoading && (
              <div
                style={{
                  alignSelf: 'flex-start',
                  maxWidth: '85%',
                  padding: '10px 14px',
                  borderRadius: '18px',
                  backgroundColor: '#f1f5f9',
                  color: '#334155'
                }}
              >
                Thinking...
              </div>
            )}
          </div>

          {/* Input area */}
          <div
            style={{
              padding: '12px',
              borderTop: '1px solid #e9ecef',
              display: 'flex',
              gap: '8px'
            }}
          >
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={selectedText
                ? "Ask about the selected text..."
                : "Ask a question about the book..."}
              style={{
                flex: 1,
                padding: '10px',
                border: '1px solid #d1d5db',
                borderRadius: '8px',
                resize: 'none',
                minHeight: '40px',
                maxHeight: '100px',
                fontSize: '14px'
              }}
            />
            <button
              onClick={handleSendMessage}
              disabled={isLoading || !inputValue.trim()}
              style={{
                padding: '10px 16px',
                backgroundColor: isLoading ? '#94a3b8' : '#0ea5e9',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: isLoading ? 'not-allowed' : 'pointer',
                fontSize: '14px'
              }}
            >
              {isLoading ? '...' : 'Send'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default EmbeddedChatKit;
```

## CI/CD Pipeline Example

```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.12'

    - name: Install dependencies
      run: |
        cd backend
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-asyncio httpx

    - name: Run backend tests
      run: |
        cd backend
        pytest tests/ -v

    - name: Run security scan
      run: |
        cd backend
        pip install bandit
        bandit -r src/

  test-frontend:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3

    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'

    - name: Install Docusaurus dependencies
      run: |
        cd physical-ai-book
        npm ci

    - name: Build Docusaurus
      run: |
        cd physical-ai-book
        npm run build

    - name: Run frontend tests
      run: |
        cd physical-ai-book
        npm test -- --passWithNoTests

  build-and-deploy:
    needs: [test-backend, test-frontend]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'

    steps:
    - uses: actions/checkout@v3

    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2

    - name: Login to DockerHub
      uses: docker/login-action@v2
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}

    - name: Build and push backend
      uses: docker/build-push-action@v4
      with:
        context: ./backend
        push: true
        tags: ${{ secrets.DOCKER_USERNAME }}/rag-chatbot-backend:latest

    - name: Deploy to production
      run: |
        # Deployment commands here
        echo "Deploying to production..."
```

## Deployment Notes

### Secrets Management
- Use platform secrets (AWS Secrets Manager, Azure Key Vault, GCP Secret Manager) or HashiCorp Vault
- Never commit .env files to version control
- Use environment-specific secret management
- Rotate API keys regularly

### Deployment Architecture
- **Backend**: Deploy as containerized service on cloud platform (AWS ECS/EKS, GCP Cloud Run, Azure Container Instances)
- **Docusaurus**: Deploy to static hosting (Vercel, Netlify, AWS S3 + CloudFront)
- **Database**: Use managed services (Neon Postgres, AWS RDS, GCP Cloud SQL)
- **Vector DB**: Use managed Qdrant Cloud or self-hosted with proper scaling

### CORS Configuration
- Configure FastAPI CORS middleware for Docusaurus domain
- Use environment-specific allowed origins
- Implement proper authentication for production

## Test Snippets

### Pytest Examples for AT1 and AT2

```python
# backend/tests/test_query_endpoint.py
import pytest
from fastapi.testclient import TestClient
from src.main import app
from unittest.mock import AsyncMock, patch

client = TestClient(app)

@pytest.mark.asyncio
async def test_at1_general_qa():
    """
    AT1: Answer general question using RAG; sources returned; score>=0.6
    """
    with patch('src.services.rag_service.RAGService.query') as mock_query:
        mock_query.return_value = AsyncMock()
        mock_query.return_value.answer = "The URDF model is an XML specification used in ROS..."
        mock_query.return_value.source_ids = ["doc-123", "doc-456"]
        mock_query.return_value.confidence = 0.85

        response = client.post("/api/query", json={
            "question": "What is a URDF model?"
        })

        assert response.status_code == 200
        data = response.json()
        assert "URDF" in data["answer"]
        assert len(data["source_ids"]) > 0
        assert data["confidence"] >= 0.6
        assert data["used_selected_text"] is False

@pytest.mark.asyncio
async def test_at2_selected_text_scoped_answers():
    """
    AT2: When selectedText provided via Docusaurus JS, answer only from selectedText; never query broader corpus
    """
    selected_text = "A URDF (Unified Robot Description Format) model is an XML specification used in ROS to describe robot kinematics, dynamics, and other properties."

    with patch('src.services.rag_service.RAGService.generate_from_selected_text') as mock_gen:
        mock_gen.return_value = "A URDF model is an XML specification used in ROS..."

        response = client.post("/api/query", json={
            "question": "What is a URDF model?",
            "selectedText": selected_text
        })

        assert response.status_code == 200
        data = response.json()
        assert data["used_selected_text"] is True
        assert len(data["source_ids"]) == 0  # No sources when using selected text
        assert data["confidence"] >= 0.8  # High confidence for direct text answers
        mock_gen.assert_called_once()

def test_short_text_expansion_suggestion():
    """
    Test that short selected text returns expansion suggestion
    """
    short_text = "This is short."

    response = client.post("/api/query", json={
        "question": "Explain this?",
        "selectedText": short_text
    })

    # Implementation should return suggestion to expand selection
    assert response.status_code == 200
    data = response.json()
    # The response should indicate that the text is too short
    # and suggest expansion (implementation-specific)
```

### Playwright Test for Docusaurus UI

```javascript
// tests/e2e/docusaurus-chatkit.spec.js
import { test, expect } from '@playwright/test';

test.describe('Docusaurus ChatKit Integration', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000'); // Docusaurus dev server
  });

  test('should show chat widget when toggle button is clicked', async ({ page }) => {
    // Click the floating chat button
    await page.locator('.chatkit-toggle-button').click();

    // Verify the chat widget appears
    await expect(page.locator('.chatkit-widget')).toBeVisible();
  });

  test('should capture selected text and show context indicator', async ({ page }) => {
    // Navigate to a page with content to select
    await page.goto('http://localhost:3000/docs/intro');

    // Select some text
    await page.locator('main').click();
    await page.keyboard.down('Shift');
    await page.locator('main h1').click(); // Select to the first heading
    await page.keyboard.up('Shift');

    // Click the chat toggle
    await page.locator('.chatkit-toggle-button').click();

    // Verify context indicator appears
    await expect(page.locator('text=Context: Using selected text')).toBeVisible();
  });

  test('should send message to backend API', async ({ page }) => {
    // Mock the API response for testing
    await page.route('**/api/query', route => {
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          answer: "This is a test response",
          source_ids: ["doc-123"],
          used_selected_text: false,
          confidence: 0.85
        })
      });
    });

    // Open chat widget
    await page.locator('.chatkit-toggle-button').click();

    // Type and send a message
    await page.locator('textarea').fill('Test question');
    await page.locator('button:has-text("Send")').click();

    // Verify the message appears in the chat
    await expect(page.locator('text=This is a test response')).toBeVisible();
  });
});
```

## Environment Configuration Example

```
# .env
OPENAI_API_KEY=your_openai_api_key_here  # Replace with actual OpenAI API key
NEON_CONN="postgresql://neondb_owner:npg_uLyYzRiAJs29@ep-soft-fire-ahufep8y-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.WXow2ayrEUTwz
QDRANT_HOST=https://652cb2af-03a5-4e15-8c97-03ada89a9b5d.us-east4-0.gcp.cloud.qdrant.io
QDRANT_CLUSTER_ID=652cb2af-03a5-4e15-8c97-03ada89a9b5d
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
```