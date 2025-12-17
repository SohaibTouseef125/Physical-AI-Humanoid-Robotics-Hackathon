"""
Content translation pipeline for textbook content
"""
from typing import Dict, Any, List, Optional
import asyncio
from datetime import datetime

from src.database.database_manager import DatabaseManager
from .translation_service import translation_service

class ContentTranslationPipeline:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    async def translate_textbook_content(self, content_id: str, target_language: str = "ur") -> bool:
        """Translate specific textbook content to target language"""
        try:
            # Get the original content
            content_query = "SELECT * FROM content WHERE id = $1"
            result = await self.db_manager.neon_connector.execute_query(content_query, content_id)

            if not result:
                return False

            original_content = dict(result[0])

            # Translate the content fields
            translated_fields = {
                'title': await translation_service.translate_text(
                    original_content['title'], target_language
                ),
                'content': await translation_service.translate_content(
                    original_content['content'], target_language
                )
            }

            # Check if translation already exists
            check_query = """
                SELECT id FROM translated_content
                WHERE original_content_id = $1 AND target_language = $2
            """
            existing = await self.db_manager.neon_connector.execute_query(
                check_query, content_id, target_language
            )

            if existing:
                # Update existing translation
                update_query = """
                    UPDATE translated_content
                    SET title = $1, content = $2, updated_at = $3
                    WHERE original_content_id = $4 AND target_language = $5
                """
                await self.db_manager.neon_connector.execute_command(
                    update_query,
                    translated_fields['title'],
                    translated_fields['content'],
                    datetime.utcnow(),
                    content_id,
                    target_language
                )
            else:
                # Create new translation
                insert_query = """
                    INSERT INTO translated_content (
                        original_content_id, target_language, title, content,
                        created_at, updated_at
                    ) VALUES ($1, $2, $3, $4, $5, $6)
                """
                await self.db_manager.neon_connector.execute_command(
                    insert_query,
                    content_id,
                    target_language,
                    translated_fields['title'],
                    translated_fields['content'],
                    datetime.utcnow(),
                    datetime.utcnow()
                )

            return True
        except Exception as e:
            print(f"Error translating content: {str(e)}")
            return False

    async def translate_all_content(self, target_language: str = "ur") -> Dict[str, Any]:
        """Translate all available content"""
        try:
            # Get all published content
            content_query = """
                SELECT id FROM content
                WHERE is_published = TRUE AND is_archived = FALSE
            """
            all_content = await self.db_manager.neon_connector.execute_query(content_query)

            results = {
                'total_content': len(all_content),
                'successful': 0,
                'failed': 0,
                'failed_content_ids': []
            }

            # Process each content item
            for i, content_row in enumerate(all_content):
                content_id = content_row['id']

                success = await self.translate_textbook_content(content_id, target_language)

                if success:
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                    results['failed_content_ids'].append(content_id)

                # Add a small delay to avoid overwhelming the API
                if i % 10 == 0:  # Every 10 translations
                    await asyncio.sleep(0.1)

            return results
        except Exception as e:
            print(f"Error in bulk translation: {str(e)}")
            return {
                'total_content': 0,
                'successful': 0,
                'failed': 0,
                'failed_content_ids': []
            }

    async def get_translated_content(self, original_content_id: str, target_language: str = "ur") -> Optional[Dict[str, Any]]:
        """Get translated content if it exists"""
        try:
            query = """
                SELECT * FROM translated_content
                WHERE original_content_id = $1 AND target_language = $2
            """
            result = await self.db_manager.neon_connector.execute_query(
                query, original_content_id, target_language
            )

            if result:
                return dict(result[0])
            return None
        except Exception as e:
            print(f"Error getting translated content: {str(e)}")
            return None

    async def cache_translation(self, original_content_id: str, target_language: str, translated_content: str) -> bool:
        """Cache a translation to avoid re-translating"""
        try:
            # Check if already cached
            check_query = """
                SELECT id FROM translation_cache
                WHERE original_content_id = $1 AND target_language = $2
            """
            existing = await self.db_manager.neon_connector.execute_query(
                check_query, original_content_id, target_language
            )

            if existing:
                # Update existing cache
                update_query = """
                    UPDATE translation_cache
                    SET translated_content = $1, updated_at = $2
                    WHERE original_content_id = $3 AND target_language = $4
                """
                await self.db_manager.neon_connector.execute_command(
                    update_query,
                    translated_content,
                    datetime.utcnow(),
                    original_content_id,
                    target_language
                )
            else:
                # Create new cache entry
                insert_query = """
                    INSERT INTO translation_cache (
                        original_content_id, target_language, translated_content,
                        created_at, updated_at
                    ) VALUES ($1, $2, $3, $4, $5)
                """
                await self.db_manager.neon_connector.execute_command(
                    insert_query,
                    original_content_id,
                    target_language,
                    translated_content,
                    datetime.utcnow(),
                    datetime.utcnow()
                )

            return True
        except Exception as e:
            print(f"Error caching translation: {str(e)}")
            return False

# Global instance
content_translation_pipeline = ContentTranslationPipeline(DatabaseManager())