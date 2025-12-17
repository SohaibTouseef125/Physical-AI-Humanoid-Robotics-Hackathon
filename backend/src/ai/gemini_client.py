"""
Gemini API Client for Question Answering

This module handles integration with the Google Gemini API for question answering
in the RAG system, providing responses based on retrieved context.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from google.generativeai import types
import os
from datetime import datetime
import json
import re

from src.models.rag_query import RAGQuery, RAGQueryResponse
from src.models.user import User

logger = logging.getLogger(__name__)


class GeminiClient:
    """Handles communication with the Gemini API for question answering"""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)

        # Configure the generative model
        self.model_name = "gemini-pro"  # Using gemini-pro for text generation
        self.model = genai.GenerativeModel(self.model_name)

        # Default generation configuration
        self.generation_config = types.GenerationConfig(
            temperature=0.7,
            max_output_tokens=2048,
            top_p=0.95,
            top_k=40,
        )

    async def answer_question(self,
                            query: str,
                            context: str = "",
                            user: Optional[User] = None,
                            conversation_history: Optional[List[Dict[str, str]]] = None) -> RAGQueryResponse:
        """
        Answer a question using the Gemini API with provided context

        Args:
            query: The question to answer
            context: Retrieved context to inform the answer
            user: Optional user information for personalization
            conversation_history: Optional conversation history for context

        Returns:
            RAGQueryResponse with the answer and metadata
        """
        logger.info(f"Answering question: {query[:100]}...")

        try:
            # Build the prompt with context
            prompt = await self._build_prompt(query, context, user, conversation_history)

            # Generate response using Gemini
            response = await self.model.generate_content_async(
                prompt,
                generation_config=self.generation_config,
                safety_settings=[
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                ]
            )

            # Extract text from response
            answer_text = response.text if response.text else "I couldn't generate a response for your query."

            # Create RAGQueryResponse object
            rag_response = RAGQueryResponse(
                query=query,
                response=answer_text,
                context_used=context[:500] + "..." if len(context) > 500 else context,  # Truncate for storage
                sources=[],  # Would be populated with actual source information
                confidence_score=self._calculate_confidence_score(answer_text, context),
                response_time=datetime.utcnow(),
                query_id="",  # Will be set by the calling function
                user_id=user.id if user else None
            )

            logger.info("Successfully generated answer using Gemini API")
            return rag_response

        except Exception as e:
            logger.error(f"Error generating answer with Gemini: {str(e)}")

            # Return a default response in case of error
            error_response = RAGQueryResponse(
                query=query,
                response="Sorry, I encountered an error while processing your question. Please try again later.",
                context_used=context[:500] + "..." if len(context) > 500 else context,
                sources=[],
                confidence_score=0.0,
                response_time=datetime.utcnow(),
                query_id="",  # Will be set by the calling function
                user_id=user.id if user else None
            )

            return error_response

    async def _build_prompt(self,
                           query: str,
                           context: str,
                           user: Optional[User] = None,
                           conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
        """Build the prompt for the Gemini API"""

        # Start with system instructions
        prompt_parts = [
            "You are an expert AI assistant for a textbook on Physical AI & Humanoid Robotics.",
            "Your role is to answer questions based on the provided context from the textbook.",
            "Be accurate, concise, and educational in your responses.",
            "If the context doesn't contain enough information to answer the question, say so clearly.",
            "Use formal academic language appropriate for intermediate-level students and professionals.",
            "\n"
        ]

        # Add user context if available
        if user:
            user_context = f"User Profile: {user.expertise_level} expertise level, "
            if user.preferred_language:
                user_context += f"prefers {user.preferred_language}, "
            user_context += f"background: {user.background_info if user.background_info else 'not specified'}"
            prompt_parts.extend([user_context, "\n"])

        # Add conversation history if available
        if conversation_history:
            prompt_parts.append("Previous conversation:")
            for turn in conversation_history[-3:]:  # Use last 3 turns for context
                prompt_parts.extend([
                    f"Q: {turn.get('query', '')}",
                    f"A: {turn.get('response', '')}",
                    ""
                ])
            prompt_parts.append("\n")

        # Add the current context
        if context.strip():
            prompt_parts.extend([
                "RELEVANT TEXTBOOK CONTENT:",
                context,
                "\n"
            ])

        # Add the current query
        prompt_parts.extend([
            "QUESTION:",
            query,
            "\n",
            "ANSWER (be concise, accurate, and cite relevant information from the context if available):"
        ])

        return "\n".join(prompt_parts)

    def _calculate_confidence_score(self, answer: str, context: str) -> float:
        """Calculate a basic confidence score based on answer quality and context usage"""
        if not context.strip():
            return 0.3  # Low confidence if no context provided

        # Check if answer references the context
        answer_lower = answer.lower()
        context_lower = context.lower()

        # Look for indicators that context was used
        context_indicators = [
            "according to", "as mentioned", "the text states", "based on",
            "in the context", "the content", "as described", "the material"
        ]

        indicator_count = sum(1 for indicator in context_indicators if indicator in answer_lower)

        # Calculate basic score based on context reference and answer length
        if indicator_count > 0:
            base_score = 0.7
        elif len(answer) > 50:  # Longer, more detailed answers
            base_score = 0.6
        else:
            base_score = 0.4

        # Adjust based on how much of the context seems to be referenced
        context_similarity = self._calculate_text_overlap(answer_lower, context_lower)
        final_score = min(1.0, base_score + (context_similarity * 0.3))

        return final_score

    def _calculate_text_overlap(self, text1: str, text2: str) -> float:
        """Calculate basic text overlap as a simple confidence indicator"""
        if not text1 or not text2:
            return 0.0

        # Get unique words from both texts
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))

        return intersection / union if union > 0 else 0.0

    async def validate_response_quality(self, query: str, response: str, context: str) -> Dict[str, Any]:
        """Validate the quality of the generated response"""
        validation_result = {
            "is_relevant": True,
            "has_sufficient_detail": True,
            "cites_context": False,
            "quality_score": 0.0,
            "feedback": []
        }

        # Check if response is related to the query
        query_lower = query.lower()
        response_lower = response.lower()

        # Check for basic relevance
        query_words = set(query_lower.split()[:10])  # First 10 words should be representative
        response_words = set(response_lower.split())

        if query_words.intersection(response_words):
            validation_result["is_relevant"] = True
        else:
            validation_result["is_relevant"] = False
            validation_result["feedback"].append("Response doesn't seem to address the query")

        # Check for sufficient detail
        if len(response) < 50:
            validation_result["has_sufficient_detail"] = False
            validation_result["feedback"].append("Response is too brief")

        # Check if context was referenced
        if any(indicator in response_lower for indicator in ["according to", "as mentioned", "the text", "context"]):
            validation_result["cites_context"] = True

        # Calculate quality score
        relevance_score = 1.0 if validation_result["is_relevant"] else 0.0
        detail_score = 1.0 if validation_result["has_sufficient_detail"] else 0.5
        context_score = 0.5 if validation_result["cites_context"] else 0.0

        validation_result["quality_score"] = (relevance_score + detail_score + context_score) / 3

        return validation_result

    async def explain_reasoning(self, query: str, response: str, context: str) -> str:
        """Generate an explanation of how the response was derived from the context"""
        explanation_prompt = f"""
        Explain how the following response was derived from the provided context for the given query.

        QUERY: {query}

        CONTEXT: {context}

        RESPONSE: {response}

        EXPLANATION:
        """

        try:
            explanation_response = await self.model.generate_content_async(
                explanation_prompt,
                generation_config=types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=512,
                    top_p=0.8,
                    top_k=20,
                )
            )

            return explanation_response.text if explanation_response.text else "Could not generate explanation."
        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            return "Could not generate explanation for this response."


# Example usage and testing
async def main():
    """Example usage of the Gemini client"""
    # This would typically be called from the main application
    # For now, just show the structure
    pass


if __name__ == "__main__":
    asyncio.run(main())