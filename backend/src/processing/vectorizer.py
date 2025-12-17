"""
Vectorization Pipeline for RAG System

This module handles the generation of embeddings for text chunks using the Gemini API.
"""

import asyncio
import logging
from typing import List, Optional
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiVectorizer:
    """Handles text vectorization using Gemini API"""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)
        self.model_name = "embedding-001"  # Using Gemini's embedding model
        self.batch_size = 10  # Maximum batch size for embedding API

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for a single text"""
        try:
            # Use the correct Google Generative AI embedding function
            result = await genai.embed_content_async(
                model=self.model_name,
                content=text,
                task_type="RETRIEVAL_DOCUMENT"  # or "RETRIEVAL_QUERY" depending on use case
            )
            return result.get('embedding', [])
        except Exception as e:
            logger.error(f"Error generating embedding for text: {str(e)}")
            return None

    async def generate_embeddings_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Generate embeddings for a batch of texts"""
        embeddings = []

        # Process in batches to respect API limits
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            batch_embeddings = []

            for text in batch:
                embedding = await self.generate_embedding(text)
                batch_embeddings.append(embedding)

            embeddings.extend(batch_embeddings)

            # Add a small delay to avoid rate limiting
            await asyncio.sleep(0.1)

        return embeddings

    async def vectorize_chunks(self, chunks: List[str]) -> List[Optional[List[float]]]:
        """Vectorize a list of text chunks"""
        logger.info(f"Vectorizing {len(chunks)} text chunks")

        embeddings = await self.generate_embeddings_batch(chunks)

        successful_embeddings = sum(1 for emb in embeddings if emb is not None)
        logger.info(f"Successfully generated {successful_embeddings}/{len(chunks)} embeddings")

        return embeddings


# Alternative implementation using a different embedding service (fallback)
class FallbackVectorizer:
    """Fallback vectorizer using a different service or local model"""

    def __init__(self):
        # This could use a local model or different embedding service
        # For example, using sentence-transformers or OpenAI
        pass

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding using fallback method"""
        # This is a placeholder implementation
        # In a real scenario, this might use a local model or different API
        import hashlib

        # Simple hash-based embedding for demonstration (not suitable for production)
        text_hash = hashlib.md5(text.encode()).hexdigest()
        embedding = [int(text_hash[i:i+2], 16) / 255.0 for i in range(0, min(128, len(text_hash)), 2)]
        # Pad/truncate to standard dimension (768 for BERT-like models)
        embedding = (embedding * (768 // len(embedding) + 1))[:768]

        return embedding

    async def generate_embeddings_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Generate embeddings for a batch of texts using fallback method"""
        embeddings = []
        for text in texts:
            embedding = await self.generate_embedding(text)
            embeddings.append(embedding)
        return embeddings


# Main vectorizer that can use either primary or fallback method
class Vectorizer:
    """Main vectorizer that tries primary method and falls back if needed"""

    def __init__(self):
        self.primary_vectorizer = None
        self.fallback_vectorizer = FallbackVectorizer()

        # Try to initialize primary vectorizer
        try:
            self.primary_vectorizer = GeminiVectorizer()
        except Exception as e:
            logger.warning(f"Could not initialize primary vectorizer: {e}")
            logger.info("Using fallback vectorizer")

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding using primary method or fallback"""
        if self.primary_vectorizer:
            try:
                return await self.primary_vectorizer.generate_embedding(text)
            except Exception as e:
                logger.warning(f"Primary vectorizer failed: {e}, using fallback")

        return await self.fallback_vectorizer.generate_embedding(text)

    async def generate_embeddings_batch(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Generate embeddings for batch using primary method or fallback"""
        if self.primary_vectorizer:
            try:
                return await self.primary_vectorizer.generate_embeddings_batch(texts)
            except Exception as e:
                logger.warning(f"Primary vectorizer batch failed: {e}, using fallback")

        return await self.fallback_vectorizer.generate_embeddings_batch(texts)

    async def vectorize_chunks(self, chunks: List[str]) -> List[Optional[List[float]]]:
        """Vectorize chunks using primary method or fallback"""
        if self.primary_vectorizer:
            try:
                return await self.primary_vectorizer.vectorize_chunks(chunks)
            except Exception as e:
                logger.warning(f"Primary vectorizer chunks failed: {e}, using fallback")

        return await self.fallback_vectorizer.generate_embeddings_batch(chunks)


# Example usage
async def main():
    """Example usage of the vectorizer"""
    vectorizer = Vectorizer()

    sample_texts = [
        "This is a sample text for embedding.",
        "Another example of text that needs to be vectorized.",
        "The quick brown fox jumps over the lazy dog."
    ]

    embeddings = await vectorizer.generate_embeddings_batch(sample_texts)

    for i, embedding in enumerate(embeddings):
        if embedding:
            print(f"Text {i}: {sample_texts[i][:30]}...")
            print(f"Embedding length: {len(embedding)}")
            print(f"First 5 values: {embedding[:5]}")
            print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())