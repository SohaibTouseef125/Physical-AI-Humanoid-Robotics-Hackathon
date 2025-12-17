"""
Translation service using Gemini API for Urdu translation
"""
from typing import Optional, Dict, Any
import os
import google.generativeai as genai
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from src.ai.gemini_client import GeminiClient

router = APIRouter()

class TranslationRequest(BaseModel):
    text: str
    source_language: str = "en"
    target_language: str = "ur"

class TranslationResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str

class TranslationService:
    def __init__(self):
        self.gemini_client = GeminiClient()

    async def translate_text(self, text: str, target_language: str = "ur", source_language: str = "en") -> str:
        """Translate text using Gemini API"""
        try:
            # Create a prompt for translation
            prompt = f"""
            Translate the following text to {target_language}:

            {text}

            Please provide only the translated text without any additional explanation.
            """

            # Use the Gemini client to translate
            response = await self.gemini_client.generate_content(prompt)
            return response if response else text  # Return original if translation fails
        except Exception as e:
            print(f"Translation error: {str(e)}")
            return text  # Return original text if translation fails

    async def translate_content(self, content: str, target_language: str = "ur") -> str:
        """Translate content (could be markdown with formatting)"""
        try:
            # For content translation, we may need to handle formatting differently
            prompt = f"""
            Translate the following educational content to {target_language}.
            Preserve the formatting, structure, and technical terminology as much as possible.
            The content may contain markdown formatting, mathematical expressions, or code snippets.

            Content to translate:
            {content}

            Provide only the translated content without additional explanation.
            """

            response = await self.gemini_client.generate_content(prompt)
            return response if response else content
        except Exception as e:
            print(f"Content translation error: {str(e)}")
            return content

# Global instance
translation_service = TranslationService()

@router.post("/translate", response_model=TranslationResponse)
async def translate(request: TranslationRequest):
    """Translate text from source to target language"""
    if request.target_language != "ur":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Currently only Urdu translation is supported"
        )

    translated_text = await translation_service.translate_text(
        request.text,
        request.target_language,
        request.source_language
    )

    return TranslationResponse(
        original_text=request.text,
        translated_text=translated_text,
        source_language=request.source_language,
        target_language=request.target_language
    )

@router.post("/translate-content")
async def translate_content(data: dict):
    """Translate educational content"""
    content = data.get("content", "")
    target_language = data.get("target_language", "ur")

    translated_content = await translation_service.translate_content(content, target_language)

    return {
        "original_content": content,
        "translated_content": translated_content,
        "target_language": target_language
    }