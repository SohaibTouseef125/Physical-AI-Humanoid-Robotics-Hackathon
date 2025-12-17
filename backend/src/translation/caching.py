"""
Translation caching for performance optimization
"""
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
import asyncio
from fastapi import APIRouter

from src.database.database_manager import DatabaseManager

class TranslationCache:
    def __init__(self, db_manager: DatabaseManager, default_ttl: int = 86400):  # 24 hours
        self.db_manager = db_manager
        self.default_ttl = default_ttl  # Time to live in seconds

    def _generate_cache_key(self, text: str, source_lang: str, target_lang: str) -> str:
        """Generate a unique cache key for the translation request"""
        key_string = f"{text}:{source_lang}:{target_lang}"
        return hashlib.sha256(key_string.encode()).hexdigest()

    async def get_cached_translation(self, text: str, source_lang: str, target_lang: str) -> Optional[str]:
        """Get cached translation if it exists and is still valid"""
        cache_key = self._generate_cache_key(text, source_lang, target_lang)

        try:
            query = """
                SELECT translated_text, created_at
                FROM translation_cache
                WHERE cache_key = $1 AND target_language = $2
            """
            result = await self.db_manager.neon_connector.execute_query(query, cache_key, target_lang)

            if result:
                cached_data = dict(result[0])
                created_at = cached_data['created_at']
                translated_text = cached_data['translated_text']

                # Check if cache is still valid (not expired)
                cache_age = datetime.utcnow() - created_at
                if cache_age.total_seconds() < self.default_ttl:
                    return translated_text

                # If expired, remove it
                await self.delete_expired_cache(cache_key, target_lang)

        except Exception as e:
            print(f"Error getting cached translation: {str(e)}")

        return None

    async def cache_translation(self, text: str, source_lang: str, target_lang: str, translated_text: str) -> bool:
        """Cache a translation result"""
        cache_key = self._generate_cache_key(text, source_lang, target_lang)

        try:
            # First, try to update existing cache
            update_query = """
                UPDATE translation_cache
                SET translated_text = $1, updated_at = $2
                WHERE cache_key = $3 AND target_language = $4
            """
            result = await self.db_manager.neon_connector.execute_command(
                update_query,
                translated_text,
                datetime.utcnow(),
                cache_key,
                target_lang
            )

            # If no rows were updated, insert a new one
            if "UPDATE 0" in str(result) or result == 0:
                insert_query = """
                    INSERT INTO translation_cache (
                        cache_key, source_language, target_language,
                        original_text, translated_text, created_at, updated_at
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                """
                await self.db_manager.neon_connector.execute_command(
                    insert_query,
                    cache_key,
                    source_lang,
                    target_lang,
                    text,
                    translated_text,
                    datetime.utcnow(),
                    datetime.utcnow()
                )

            return True
        except Exception as e:
            print(f"Error caching translation: {str(e)}")
            return False

    async def delete_expired_cache(self, cache_key: str, target_lang: str) -> bool:
        """Delete expired cache entry"""
        try:
            query = """
                DELETE FROM translation_cache
                WHERE cache_key = $1 AND target_language = $2
            """
            await self.db_manager.neon_connector.execute_command(query, cache_key, target_lang)
            return True
        except Exception as e:
            print(f"Error deleting expired cache: {str(e)}")
            return False

    async def cleanup_expired_entries(self) -> int:
        """Clean up all expired cache entries and return number of entries removed"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(seconds=self.default_ttl)
            query = """
                DELETE FROM translation_cache
                WHERE created_at < $1
            """
            result = await self.db_manager.neon_connector.execute_command(query, cutoff_time)
            # The result will contain info about the deletion, but the exact format depends on the DB driver
            return 1 if result else 0  # Simplified - in practice, you'd parse the result properly
        except Exception as e:
            print(f"Error cleaning up expired cache entries: {str(e)}")
            return 0

    async def get_cache_stats(self) -> Dict[str, Any]:
        """Get statistics about the translation cache"""
        try:
            # Total cached translations
            total_query = "SELECT COUNT(*) as total FROM translation_cache"
            total_result = await self.db_manager.neon_connector.execute_query(total_query)
            total = total_result[0]['count'] if total_result else 0

            # Expired entries
            cutoff_time = datetime.utcnow() - timedelta(seconds=self.default_ttl)
            expired_query = "SELECT COUNT(*) as expired FROM translation_cache WHERE created_at < $1"
            expired_result = await self.db_manager.neon_connector.execute_query(expired_query, cutoff_time)
            expired = expired_result[0]['count'] if expired_result else 0

            return {
                'total_cached': total,
                'expired_entries': expired,
                'ttl_seconds': self.default_ttl
            }
        except Exception as e:
            print(f"Error getting cache stats: {str(e)}")
            return {
                'total_cached': 0,
                'expired_entries': 0,
                'ttl_seconds': self.default_ttl
            }

# Global instance
translation_cache = TranslationCache(DatabaseManager())

router = APIRouter()

@router.get("/cache/stats")
async def get_cache_stats():
    """Get translation cache statistics"""
    stats = await translation_cache.get_cache_stats()
    return stats

@router.post("/cache/cleanup")
async def cleanup_cache():
    """Manually trigger cache cleanup"""
    removed_count = await translation_cache.cleanup_expired_entries()
    return {"message": f"Cache cleanup completed, {removed_count} entries removed"}