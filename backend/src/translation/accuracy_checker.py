"""
Translation accuracy verification system
"""
from typing import Dict, Any, List, Tuple
import re
from difflib import SequenceMatcher
from fastapi import APIRouter

class TranslationAccuracyChecker:
    def __init__(self):
        # Common technical terms in AI/Humanoid Robotics that should be preserved
        self.technical_terms = {
            'ur': {  # Urdu equivalents or terms to preserve
                'physical ai': 'فزکل ای آئی',
                'humanoid robotics': 'ہیومنوائڈ روبوٹکس',
                'embodied intelligence': 'ایمبوڈیڈ انٹیلی جنس',
                'simulation': 'سمولیشن',
                'reinforcement learning': 'رینفورسمنٹ لرننگ',
                'control system': 'کنٹرول سسٹم',
                'actuator': 'ایکچوایٹر',
                'locomotion': 'لوکوموشن',
                'manipulation': 'مینویولیشن',
                'perception': 'پریسیپشن',
                'dynamics': 'ڈائنا مکس',
                'kinematics': 'کینمیٹکس',
                'balance control': 'بیلنس کنٹرول',
                'zero moment point': 'زیرو مومنٹ پوائنٹ',
                'zmp': 'زیڈ ایم پی',
                'center of mass': 'سینٹر آف ماس',
                'com': 'کام',
                'tactile sensing': 'ٹیکٹائل سینسنگ',
                'state estimation': 'اسٹیٹ اسٹیمیشن',
                'environment modeling': 'ماحول ماڈلنگ'
            }
        }

    def check_translation_accuracy(self, original: str, translated: str, target_language: str = "ur") -> Dict[str, Any]:
        """Check the accuracy of a translation"""
        accuracy_score = self._calculate_similarity_score(original, translated)
        issues = self._identify_translation_issues(original, translated, target_language)

        return {
            'accuracy_score': accuracy_score,
            'issues': issues,
            'is_acceptable': accuracy_score >= 0.7,  # Threshold for acceptable translation
            'suggestions': self._generate_suggestions(original, translated, issues)
        }

    def _calculate_similarity_score(self, original: str, translated: str) -> float:
        """Calculate similarity score between original and translated text"""
        # This is a simple similarity measure; in production, you might use more sophisticated methods
        return SequenceMatcher(None, original.lower(), translated.lower()).ratio()

    def _identify_translation_issues(self, original: str, translated: str, target_language: str) -> List[Dict[str, Any]]:
        """Identify potential issues in the translation"""
        issues = []

        # Check for missing technical terms (if we have them for the target language)
        if target_language in self.technical_terms:
            for eng_term, target_term in self.technical_terms[target_language].items():
                if eng_term.lower() in original.lower() and target_term not in translated:
                    issues.append({
                        'type': 'missing_technical_term',
                        'term': eng_term,
                        'expected_translation': target_term,
                        'description': f'Technical term "{eng_term}" not found in translation'
                    })

        # Check for excessive length change (potential indicator of hallucination or over-translation)
        original_len = len(original.split())
        translated_len = len(translated.split())

        if original_len > 0:
            length_ratio = translated_len / original_len
            if length_ratio > 3.0:  # More than 3x longer
                issues.append({
                    'type': 'excessive_length',
                    'original_word_count': original_len,
                    'translated_word_count': translated_len,
                    'ratio': length_ratio,
                    'description': 'Translation is significantly longer than original (possible hallucination)'
                })
            elif length_ratio < 0.3:  # Less than 1/3 the length
                issues.append({
                    'type': 'insufficient_length',
                    'original_word_count': original_len,
                    'translated_word_count': translated_len,
                    'ratio': length_ratio,
                    'description': 'Translation is significantly shorter than original (possible information loss)'
                })

        # Check for common translation errors
        # Check for untranslatable characters remaining
        if target_language == 'ur':  # For Urdu, check if English content is still present when it shouldn't be
            # Count English vs non-English characters
            english_chars = len(re.findall(r'[a-zA-Z]', translated))
            total_chars = len(re.sub(r'[\s\d\W]', '', translated))  # Non-whitespace, non-digit, non-punctuation

            if total_chars > 0 and (english_chars / total_chars) > 0.5:
                issues.append({
                    'type': 'language_mismatch',
                    'english_ratio': english_chars / total_chars,
                    'description': 'High proportion of English characters in Urdu translation'
                })

        return issues

    def _generate_suggestions(self, original: str, translated: str, issues: List[Dict[str, Any]]) -> List[str]:
        """Generate suggestions for improving translation"""
        suggestions = []

        for issue in issues:
            if issue['type'] == 'missing_technical_term':
                suggestions.append(f"Consider including the technical term '{issue['expected_translation']}' for '{issue['term']}'")
            elif issue['type'] == 'excessive_length':
                suggestions.append("Translation appears too verbose; consider a more concise translation")
            elif issue['type'] == 'insufficient_length':
                suggestions.append("Translation appears too brief; important information may have been omitted")
            elif issue['type'] == 'language_mismatch':
                suggestions.append("Verify that the translation properly converts to the target script/language")

        return suggestions

    def validate_translation_for_response(self, original_response: str, translated_response: str) -> bool:
        """Validate if a chatbot response translation maintains technical accuracy"""
        # For chatbot responses, we're particularly concerned about preserving
        # technical accuracy and context
        accuracy_check = self.check_translation_accuracy(original_response, translated_response)

        # In addition to the general checks, ensure that if the original contained
        # specific technical information, the translation should preserve it
        if accuracy_check['accuracy_score'] < 0.6:
            return False

        # Check if there are critical technical term issues
        critical_issues = [
            issue for issue in accuracy_check['issues']
            if issue['type'] in ['missing_technical_term', 'language_mismatch']
        ]

        return len(critical_issues) == 0

# Global instance
translation_accuracy_checker = TranslationAccuracyChecker()

router = APIRouter()

@router.post("/accuracy/check")
async def check_translation_accuracy(data: dict):
    """Check the accuracy of a translation"""
    original = data.get('original', '')
    translated = data.get('translated', '')
    target_language = data.get('target_language', 'ur')

    if not original or not translated:
        return {"error": "Both original and translated text are required"}

    accuracy_result = translation_accuracy_checker.check_translation_accuracy(
        original, translated, target_language
    )

    return accuracy_result

@router.post("/accuracy/validate-response")
async def validate_response_translation(data: dict):
    """Validate if a chatbot response translation is technically accurate"""
    original_response = data.get('original_response', '')
    translated_response = data.get('translated_response', '')

    if not original_response or not translated_response:
        return {"error": "Both original and translated response are required"}

    is_valid = translation_accuracy_checker.validate_translation_for_response(
        original_response, translated_response
    )

    return {
        "is_valid": is_valid,
        "original_response": original_response,
        "translated_response": translated_response
    }