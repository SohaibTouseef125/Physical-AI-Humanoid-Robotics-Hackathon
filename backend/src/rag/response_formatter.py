"""
Response Formatting and Validation for RAG System

This module handles the formatting and validation of responses from the AI system,
ensuring they meet quality standards and are properly structured for the textbook context.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
import re
from datetime import datetime
from dataclasses import dataclass
import bleach
from urllib.parse import urlparse

from src.models.rag_query import RAGQueryResponse
from src.models.content import TextbookContent

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """Result of response validation"""
    is_valid: bool
    quality_score: float
    issues: List[str]
    suggestions: List[str]


class ResponseFormatter:
    """Handles formatting and validation of AI responses"""

    def __init__(self):
        self.min_response_length = 20  # Minimum number of characters
        self.max_response_length = 5000  # Maximum number of characters
        self.max_citations = 10  # Maximum number of citations to include
        self.quality_threshold = 0.6  # Minimum quality score to accept response

    def format_response(self,
                       response: str,
                       query: str,
                       context_used: str,
                       sources: List[Dict[str, Any]] = None) -> str:
        """
        Format the raw AI response for presentation to users

        Args:
            response: Raw response from AI model
            query: Original query
            context_used: Context used to generate response
            sources: List of sources referenced in the response

        Returns:
            Formatted response string
        """
        logger.info("Formatting AI response")

        # Clean the response of any potentially harmful content
        cleaned_response = self._sanitize_response(response)

        # Structure the response with proper formatting
        formatted_parts = []

        # Add the main response
        formatted_parts.append(cleaned_response)

        # Add sources/references if available
        if sources:
            formatted_parts.append("\n---")
            formatted_parts.append("**Sources Referenced:**")
            for i, source in enumerate(sources[:self.max_citations], 1):
                title = source.get('title', 'Untitled')
                url = source.get('url', '')
                formatted_parts.append(f"{i}. {title}")
                if url:
                    formatted_parts.append(f"   URL: {url}")

        # Add context indicator
        if context_used:
            formatted_parts.append(f"\n*Response based on textbook content.*")

        formatted_response = "\n\n".join(formatted_parts)

        logger.info("Successfully formatted response")
        return formatted_response

    def _sanitize_response(self, response: str) -> str:
        """Sanitize response to remove potentially harmful content"""
        # Use bleach to sanitize HTML content
        sanitized = bleach.clean(response, tags=['p', 'br', 'strong', 'em', 'ul', 'ol', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'],
                                attributes={}, strip=True)

        # Remove any script tags that might have slipped through
        sanitized = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', sanitized, flags=re.IGNORECASE)

        # Remove any javascript: or data: URLs
        sanitized = re.sub(r'javascript:', '', sanitized, flags=re.IGNORECASE)
        sanitized = re.sub(r'data:', '', sanitized, flags=re.IGNORECASE)

        return sanitized

    async def validate_response(self,
                               response: RAGQueryResponse,
                               original_query: str,
                               context_used: str) -> ValidationResult:
        """
        Validate the quality and appropriateness of the AI response

        Args:
            response: The RAGQueryResponse to validate
            original_query: The original query that generated this response
            context_used: The context used to generate the response

        Returns:
            ValidationResult with validation details
        """
        logger.info("Validating response quality")

        issues = []
        suggestions = []

        # Check response length
        response_length = len(response.response)
        if response_length < self.min_response_length:
            issues.append(f"Response too short ({response_length} chars), minimum is {self.min_response_length}")
            suggestions.append("Provide a more detailed answer to the question")
        elif response_length > self.max_response_length:
            issues.append(f"Response too long ({response_length} chars), maximum is {self.max_response_length}")
            suggestions.append("Condense the response to be more concise")

        # Check for relevance to query
        relevance_score = await self._check_query_relevance(response.response, original_query)
        if relevance_score < 0.3:
            issues.append(f"Response has low relevance to the query (score: {relevance_score:.2f})")
            suggestions.append("Ensure the response directly addresses the question asked")

        # Check for appropriate content
        content_issues = self._check_appropriate_content(response.response)
        issues.extend(content_issues)

        # Check for proper structure
        structure_issues = self._check_response_structure(response.response)
        issues.extend(structure_issues)

        # Calculate quality score (0-1 scale)
        quality_score = self._calculate_quality_score(
            response.response,
            original_query,
            context_used,
            relevance_score,
            len(issues)
        )

        # Check if response passes validation
        is_valid = quality_score >= self.quality_threshold and len(issues) == 0

        validation_result = ValidationResult(
            is_valid=is_valid,
            quality_score=quality_score,
            issues=issues,
            suggestions=suggestions
        )

        logger.info(f"Response validation completed with score {quality_score:.2f}, valid: {is_valid}")
        return validation_result

    async def _check_query_relevance(self, response: str, query: str) -> float:
        """Check how relevant the response is to the original query"""
        response_lower = response.lower()
        query_lower = query.lower()

        # Simple word overlap approach
        query_words = set(query_lower.split())
        response_words = set(response_lower.split())

        if not query_words:
            return 0.0

        overlap = len(query_words.intersection(response_words))
        total_query_words = len(query_words)

        # Calculate overlap ratio
        overlap_ratio = overlap / total_query_words if total_query_words > 0 else 0.0

        # Also check for semantic similarity using simple approach
        query_len = len(query)
        response_len = len(response)

        if query_len == 0 or response_len == 0:
            return 0.0

        # Normalize overlap ratio based on response length
        normalized_overlap = overlap_ratio * min(1.0, response_len / (query_len * 2))

        return min(1.0, normalized_overlap)

    def _check_appropriate_content(self, response: str) -> List[str]:
        """Check for inappropriate content in the response"""
        issues = []

        # Check for profanity (simple approach)
        profanity_patterns = [
            r'\b(damn|hell|crap|idiot|stupid|dumb|fool)\b',
            # Add more patterns as needed
        ]

        for pattern in profanity_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                issues.append("Response may contain inappropriate language")
                break

        # Check for personal attacks
        personal_attack_patterns = [
            r'\byou are (stupid|dumb|idiotic|crazy)\b',
            # Add more patterns as needed
        ]

        for pattern in personal_attack_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                issues.append("Response appears to contain personal attacks")
                break

        # Check for off-topic content
        off_topic_indicators = [
            "weather", "sports", "unrelated", "different topic"
        ]

        response_lower = response.lower()
        for indicator in off_topic_indicators:
            if indicator in response_lower:
                issues.append(f"Response may be off-topic (mentions: {indicator})")
                break

        return issues

    def _check_response_structure(self, response: str) -> List[str]:
        """Check for proper response structure"""
        issues = []

        # Check if response starts with a greeting that might be inappropriate
        greeting_patterns = [
            r'^(hi|hello|hey|greetings)',
        ]

        for pattern in greeting_patterns:
            if re.match(pattern, response.strip(), re.IGNORECASE):
                issues.append("Response should not begin with casual greetings in educational context")
                break

        # Check for proper academic tone
        if response.count('!') > response.count('.') * 0.1:  # More than 10% exclamation marks
            issues.append("Response has too many exclamation marks for academic context")

        # Check for run-on sentences (very long sentences without punctuation)
        sentences = re.split(r'[.!?]+', response)
        very_long_sentences = [s for s in sentences if len(s.strip()) > 300]
        if very_long_sentences:
            issues.append(f"Response contains very long sentences that may be hard to read ({len(very_long_sentences)} instances)")

        return issues

    def _calculate_quality_score(self,
                                response: str,
                                query: str,
                                context: str,
                                relevance_score: float,
                                issue_count: int) -> float:
        """Calculate overall quality score for the response"""
        # Start with relevance score as base
        score = relevance_score

        # Adjust for response length appropriateness
        response_length = len(response)
        if self.min_response_length <= response_length <= self.max_response_length:
            length_score = 1.0
        else:
            # Penalize for being too short or too long
            if response_length < self.min_response_length:
                length_score = min(1.0, response_length / self.min_response_length)
            else:
                length_score = max(0.3, 1.0 - (response_length - self.max_response_length) / self.max_response_length)

        # Adjust for number of issues
        max_issues_before_penalty = 2
        if issue_count > max_issues_before_penalty:
            issue_penalty = min(0.5, (issue_count - max_issues_before_penalty) * 0.1)
            score = max(0.1, score - issue_penalty)

        # Combine scores (weighted average)
        final_score = (score * 0.6 + length_score * 0.4)

        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, final_score))

    def format_for_web_display(self, response: str) -> str:
        """Format response specifically for web display with proper HTML"""
        # Convert markdown-style formatting to HTML
        html_response = response

        # Convert headers
        html_response = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html_response, flags=re.MULTILINE)
        html_response = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html_response, flags=re.MULTILINE)
        html_response = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html_response, flags=re.MULTILINE)

        # Convert bold and italic (simplified)
        html_response = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html_response)
        html_response = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html_response)

        # Convert bullet points
        html_response = re.sub(r'^\s*[-*]\s+(.+)$', r'<li>\1</li>', html_response, flags=re.MULTILINE)
        # Wrap lists
        html_response = re.sub(r'(<li>.+?</li>)+', r'<ul>\g<0></ul>', html_response, flags=re.DOTALL)

        # Add paragraphs
        paragraphs = html_response.split('\n\n')
        formatted_paragraphs = []
        for p in paragraphs:
            if p.strip() and not p.startswith('<'):
                p = f'<p>{p.strip()}</p>'
            formatted_paragraphs.append(p)

        return '\n'.join(formatted_paragraphs)

    def extract_citations(self, response: str, available_sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract and validate citations from the response"""
        citations = []

        # Look for citation patterns in the response
        citation_patterns = [
            r'\[(\d+)\]',  # Numeric citations [1], [2], etc.
            r'\[([a-zA-Z0-9_\-:]+)\]',  # Named citations [Author2023], etc.
        ]

        for pattern in citation_patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                # Find matching source
                for source in available_sources:
                    if match in str(source.get('id', '')) or match in str(source.get('title', '')):
                        citations.append(source)
                        break

        # Limit to max citations
        return citations[:self.max_citations]

    async def generate_response_summary(self, response: RAGQueryResponse) -> Dict[str, Any]:
        """Generate a summary of the response for analytics and quality tracking"""
        summary = {
            "response_length": len(response.response),
            "query_length": len(response.query),
            "context_length": len(response.context_used),
            "contains_citations": bool(response.sources),
            "response_time": response.response_time.isoformat() if response.response_time else None,
            "estimated_quality": response.confidence_score,
            "content_type": await self._classify_content_type(response.response),
            "complexity_level": await self._estimate_complexity_level(response.response)
        }

        return summary

    async def _classify_content_type(self, response: str) -> str:
        """Classify the type of content in the response"""
        response_lower = response.lower()

        # Check for different content types
        if any(keyword in response_lower for keyword in ['definition', 'defined as', 'is defined']):
            return 'definition'
        elif any(keyword in response_lower for keyword in ['process', 'steps', 'procedure', 'algorithm']):
            return 'procedure'
        elif any(keyword in response_lower in ['example', 'for example', 'instance']):
            return 'example'
        elif any(keyword in response_lower for keyword in ['equation', 'formula', 'math', 'calculate']):
            return 'mathematical'
        elif any(keyword in response_lower for keyword in ['advantage', 'benefit', 'disadvantage', 'drawback']):
            return 'comparison'
        else:
            return 'explanatory'

    async def _estimate_complexity_level(self, response: str) -> str:
        """Estimate the complexity level of the response"""
        # Simple heuristic based on sentence structure and vocabulary
        sentences = re.split(r'[.!?]+', response)
        avg_sentence_length = sum(len(s.split()) for s in sentences if s.strip()) / len([s for s in sentences if s.strip()])

        if avg_sentence_length > 25:
            return 'advanced'
        elif avg_sentence_length > 15:
            return 'intermediate'
        else:
            return 'basic'


# Example usage and testing
async def main():
    """Example usage of the response formatter"""
    formatter = ResponseFormatter()

    sample_response = RAGQueryResponse(
        query="What is embodied intelligence?",
        response="Embodied intelligence is a principle where the physical form of an agent influences its cognitive processes. Unlike traditional AI that operates in digital domains, embodied systems leverage their physical interaction with the environment as part of their intelligence.",
        context_used="Physical AI principles section discussing embodied cognition...",
        sources=[{"title": "Physical AI Fundamentals", "url": "textbook/chapter1"}],
        confidence_score=0.85,
        response_time=datetime.utcnow(),
        query_id="test_query_1",
        user_id="test_user_1"
    )

    # Validate the response
    validation = await formatter.validate_response(sample_response, sample_response.query, sample_response.context_used)
    print(f"Validation result: Valid={validation.is_valid}, Score={validation.quality_score:.2f}")
    print(f"Issues: {validation.issues}")
    print(f"Suggestions: {validation.suggestions}")


if __name__ == "__main__":
    asyncio.run(main())