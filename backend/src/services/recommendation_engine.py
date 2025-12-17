"""
Content recommendation engine based on user profile and behavior
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import random
from fastapi import APIRouter, Depends

from src.database.database_manager import DatabaseManager
from src.auth.auth_service import get_current_user
from .user_profile_service import user_profile_service

router = APIRouter()

class RecommendationEngine:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    async def get_content_recommendations(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get personalized content recommendations for a user"""
        # Get user's personalization profile
        profile = await user_profile_service.get_personalization_profile(user_id)

        # Get user's learning history/progress (simplified for this example)
        user_background = "general"
        if profile:
            user_background = profile.background or "general"

        # Query for content that matches user's background and interests
        try:
            # This is a simplified recommendation algorithm
            # In a real system, this would use more sophisticated ML models
            query = """
                SELECT * FROM content
                WHERE is_published = TRUE
                AND is_archived = FALSE
                AND ($1 = ANY(target_backgrounds) OR $1 = 'general')
                ORDER BY RANDOM()
                LIMIT $2
            """
            results = await self.db_manager.neon_connector.execute_query(query, user_background, limit)

            recommendations = []
            for row in results:
                recommendations.append(dict(row))

            return recommendations
        except Exception as e:
            print(f"Error getting recommendations: {str(e)}")
            # Fallback: return random content
            query = """
                SELECT * FROM content
                WHERE is_published = TRUE
                AND is_archived = FALSE
                ORDER BY RANDOM()
                LIMIT $1
            """
            results = await self.db_manager.neon_connector.execute_query(query, limit)

            recommendations = []
            for row in results:
                recommendations.append(dict(row))

            return recommendations

    async def get_contextual_recommendations(self, user_id: str, current_content_id: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Get content recommendations based on currently viewed content"""
        try:
            # Get current content details
            content_query = "SELECT * FROM content WHERE id = $1"
            current_content = await self.db_manager.neon_connector.execute_query(content_query, current_content_id)

            if not current_content:
                return await self.get_content_recommendations(user_id, limit)

            current_content = dict(current_content[0])

            # Find related content based on category, tags, or similarity
            if current_content.get('category'):
                query = """
                    SELECT * FROM content
                    WHERE is_published = TRUE
                    AND is_archived = FALSE
                    AND category = $1
                    AND id != $2
                    ORDER BY RANDOM()
                    LIMIT $3
                """
                results = await self.db_manager.neon_connector.execute_query(
                    query,
                    current_content['category'],
                    current_content_id,
                    limit
                )
            else:
                # Fallback to random recommendations
                return await self.get_content_recommendations(user_id, limit)

            recommendations = []
            for row in results:
                recommendations.append(dict(row))

            return recommendations
        except Exception as e:
            print(f"Error getting contextual recommendations: {str(e)}")
            return await self.get_content_recommendations(user_id, limit)

# Global instance
recommendation_engine = RecommendationEngine(DatabaseManager())

@router.get("/recommendations")
async def get_recommendations(
    limit: int = 5,
    current_user: dict = Depends(get_current_user)
):
    """Get personalized content recommendations"""
    recommendations = await recommendation_engine.get_content_recommendations(
        current_user['sub'],
        limit
    )
    return {"recommendations": recommendations}

@router.get("/recommendations/contextual")
async def get_contextual_recommendations(
    current_content_id: str,
    limit: int = 3,
    current_user: dict = Depends(get_current_user)
):
    """Get contextual content recommendations"""
    recommendations = await recommendation_engine.get_contextual_recommendations(
        current_user['sub'],
        current_content_id,
        limit
    )
    return {"recommendations": recommendations}