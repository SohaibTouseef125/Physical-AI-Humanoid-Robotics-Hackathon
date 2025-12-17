import google.generativeai as genai
import os
import asyncio
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    async def generate_answer(self, prompt: str) -> Tuple[str, float]:
        """
        Generate an answer using Gemini and return confidence score.
        The confidence score is a simple heuristic based on response quality.
        """
        try:
            response = await self.model.generate_content_async(prompt)

            if response.text:
                # Simple confidence calculation - in real implementation,
                # this could be more sophisticated
                answer = response.text
                confidence = self._calculate_confidence(answer)
                return answer, confidence
            else:
                return "I couldn't generate a response based on the provided information.", 0.5

        except Exception as e:
            logger.error(f"Error generating answer with Gemini: {str(e)}")
            raise

    def _calculate_confidence(self, answer: str) -> float:
        """
        Calculate a simple confidence score based on answer characteristics.
        This is a basic implementation - real implementation would be more sophisticated.
        """
        # Simple heuristic: longer, more complete answers get higher confidence
        if len(answer) < 20:
            return 0.3  # Low confidence for very short answers
        elif "sorry" in answer.lower() or "cannot" in answer.lower() or "don't know" in answer.lower():
            return 0.4  # Lower confidence for uncertain answers
        else:
            return 0.8  # Higher confidence for substantive answers

    async def generate_embeddings(self, text: str) -> List[float]:
        """
        Generate embeddings for the given text using Gemini's embedding model.
        """
        try:
            result = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Error generating embeddings with Gemini: {str(e)}")
            raise