import logging
from typing import List, Tuple, Dict, Any, Optional
from datetime import datetime
import uuid

from src.models.rag_query import RAGQuery, RAGQueryResponse
from src.models.user import User
from src.database.qdrant_connector import QdrantConnector
from src.database.neon_connector import NeonConnector
from src.ai.gemini_client import GeminiClient
from src.rag.context_injector import ContextInjector
from src.rag.retriever import VectorRetriever
from src.rag.response_formatter import ResponseFormatter

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self,
                 qdrant_connector: QdrantConnector,
                 neon_connector: NeonConnector,
                 gemini_client: GeminiClient,
                 response_formatter: ResponseFormatter):
        self.qdrant_connector = qdrant_connector
        self.neon_connector = neon_connector
        self.gemini_client = gemini_client
        self.response_formatter = response_formatter
        self.retriever = VectorRetriever(qdrant_connector)
        self.context_injector = ContextInjector(qdrant_connector)

    async def generate_from_selected_text(self,
                                        question: str,
                                        selected_text: str,
                                        user: Optional[User] = None) -> RAGQueryResponse:
        """
        Generate an answer using ONLY the selected text as the source.
        This method bypasses vector retrieval and only uses the provided selected_text.
        """
        try:
            # Format the context with the selected text
            context = f"USER SELECTED TEXT:\n{selected_text}\n\nQUESTION: {question}"

            # Generate answer using Gemini with the selected text as context
            response = await self.gemini_client.answer_question(
                query=question,
                context=selected_text,
                user=user
            )

            # Validate the response
            validation_result = await self.response_formatter.validate_response(
                response,
                question,
                selected_text
            )

            # Format the response for presentation
            formatted_answer = self.response_formatter.format_response(
                response.response,
                question,
                selected_text,
                response.sources
            )

            # Update the response with formatted content
            response.response = formatted_answer

            return response

        except Exception as e:
            logger.error(f"Error generating answer from selected text: {str(e)}")
            raise

    async def generate_from_retrieval(self,
                                    question: str,
                                    user: Optional[User] = None,
                                    content_id: Optional[str] = None,
                                    section: Optional[str] = None,
                                    chapter: Optional[str] = None,
                                    top_k: int = 5) -> RAGQueryResponse:
        """
        Generate an answer by first retrieving relevant documents from the vector store,
        then using those documents to generate an answer.
        """
        try:
            # Retrieve relevant context from vector database
            retrieved_results = await self.retriever.retrieve_with_reranking(
                query=question,
                top_k=top_k,
                rerank_k=top_k * 2
            )

            # Build context from retrieved documents
            context_parts = []
            sources = []

            for result in retrieved_results:
                content = result.chunk.text
                metadata = result.chunk.metadata

                if content:
                    context_parts.append(content)

                # Collect source information
                sources.append({
                    "id": result.chunk.id,
                    "title": metadata.get("title", ""),
                    "section": metadata.get("section", ""),
                    "chapter": metadata.get("chapter", ""),
                    "score": result.score
                })

            context = "\n\n".join(context_parts) if context_parts else ""

            # Generate answer using Gemini with retrieved context
            response = await self.gemini_client.answer_question(
                query=question,
                context=context,
                user=user
            )

            # Update sources in response
            response.sources = sources

            # Validate the response
            validation_result = await self.response_formatter.validate_response(
                response,
                question,
                context
            )

            # Format the response for presentation
            formatted_answer = self.response_formatter.format_response(
                response.response,
                question,
                context,
                sources
            )

            # Update the response with formatted content
            response.response = formatted_answer

            return response

        except Exception as e:
            logger.error(f"Error generating answer from retrieval: {str(e)}")
            raise

    async def process_with_hybrid_context(self,
                                        question: str,
                                        selected_text: Optional[str] = None,
                                        user: Optional[User] = None,
                                        content_id: Optional[str] = None,
                                        section: Optional[str] = None,
                                        chapter: Optional[str] = None,
                                        top_k: int = 5) -> RAGQueryResponse:
        """
        Process a question with both user-selected text and retrieved context.
        """
        try:
            # Inject context from user selection if provided
            user_context_chunks = []
            if selected_text:
                user_context_chunks = await self.context_injector.inject_context_from_selection(
                    selected_text,
                    {"user_provided": True}
                )

            # Retrieve relevant context from vector database
            retrieved_results = await self.retriever.retrieve_with_reranking(
                query=question,
                top_k=top_k,
                rerank_k=top_k * 2
            )

            # Combine contexts
            all_context_chunks = await self.context_injector.combine_contexts(
                user_context_chunks,
                [result.chunk for result in retrieved_results]
            )

            # Format context for LLM
            formatted_context = await self.context_injector.format_context_for_llm(
                all_context_chunks,
                question
            )

            # Generate answer using Gemini
            response = await self.gemini_client.answer_question(
                query=question,
                context=formatted_context,
                user=user
            )

            # Extract sources from the retrieved results
            sources = []
            for result in retrieved_results:
                sources.append({
                    "id": result.chunk.id,
                    "title": result.chunk.metadata.get("title", ""),
                    "section": result.chunk.metadata.get("section", ""),
                    "chapter": result.chunk.metadata.get("chapter", ""),
                    "score": result.score
                })

            response.sources = sources

            # Validate the response
            validation_result = await self.response_formatter.validate_response(
                response,
                question,
                formatted_context
            )

            # Format the response for presentation
            formatted_answer = self.response_formatter.format_response(
                response.response,
                question,
                formatted_context,
                sources
            )

            # Update the response with formatted content
            response.response = formatted_answer

            return response

        except Exception as e:
            logger.error(f"Error processing with hybrid context: {str(e)}")
            raise

    async def save_rag_query(self, query: RAGQuery) -> bool:
        """
        Save a RAG query to the database
        """
        try:
            return await self.neon_connector.save_rag_query(query)
        except Exception as e:
            logger.error(f"Error saving RAG query: {str(e)}")
            return False

    async def get_user_rag_queries(self, user_id: str, limit: int = 20, offset: int = 0) -> List[RAGQuery]:
        """
        Get RAG queries for a specific user
        """
        try:
            return await self.neon_connector.get_user_rag_queries(user_id, limit, offset)
        except Exception as e:
            logger.error(f"Error getting user RAG queries: {str(e)}")
            return []