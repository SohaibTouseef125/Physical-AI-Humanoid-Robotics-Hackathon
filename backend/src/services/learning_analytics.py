"""
Progress tracking and learning analytics system
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends

from src.database.database_manager import DatabaseManager
from src.auth.auth_service import get_current_user

router = APIRouter()

class LearningAnalyticsService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    async def track_content_progress(self, user_id: str, content_id: str, progress: float, time_spent: int) -> bool:
        """Track user's progress on specific content"""
        try:
            # Check if progress record already exists
            query = "SELECT id FROM content_progress WHERE user_id = $1 AND content_id = $2"
            existing = await self.db_manager.neon_connector.execute_query(query, user_id, content_id)

            if existing:
                # Update existing record
                update_query = """
                    UPDATE content_progress
                    SET progress = $1, time_spent = $2, updated_at = $3
                    WHERE user_id = $4 AND content_id = $5
                """
                await self.db_manager.neon_connector.execute_command(
                    update_query,
                    progress,
                    time_spent,
                    datetime.utcnow(),
                    user_id,
                    content_id
                )
            else:
                # Create new record
                insert_query = """
                    INSERT INTO content_progress (
                        user_id, content_id, progress, time_spent, created_at, updated_at
                    ) VALUES ($1, $2, $3, $4, $5, $6)
                """
                await self.db_manager.neon_connector.execute_command(
                    insert_query,
                    user_id,
                    content_id,
                    progress,
                    time_spent,
                    datetime.utcnow(),
                    datetime.utcnow()
                )

            return True
        except Exception as e:
            print(f"Error tracking content progress: {str(e)}")
            return False

    async def get_user_progress(self, user_id: str) -> Dict[str, Any]:
        """Get user's overall learning progress"""
        try:
            # Get content progress summary
            query = """
                SELECT
                    COUNT(*) as total_contents,
                    COUNT(CASE WHEN progress = 100 THEN 1 END) as completed_contents,
                    AVG(progress) as avg_progress,
                    SUM(time_spent) as total_time_spent
                FROM content_progress
                WHERE user_id = $1
            """
            progress_summary = await self.db_manager.neon_connector.execute_query(query, user_id)
            summary = dict(progress_summary[0]) if progress_summary else {
                'total_contents': 0,
                'completed_contents': 0,
                'avg_progress': 0,
                'total_time_spent': 0
            }

            # Get recently accessed content
            recent_query = """
                SELECT cp.content_id, c.title, cp.progress, cp.time_spent, cp.updated_at
                FROM content_progress cp
                JOIN content c ON cp.content_id = c.id
                WHERE cp.user_id = $1
                ORDER BY cp.updated_at DESC
                LIMIT 10
            """
            recent_progress = await self.db_manager.neon_connector.execute_query(recent_query, user_id)

            return {
                'progress_summary': summary,
                'recent_progress': [dict(row) for row in recent_progress]
            }
        except Exception as e:
            print(f"Error getting user progress: {str(e)}")
            return {
                'progress_summary': {
                    'total_contents': 0,
                    'completed_contents': 0,
                    'avg_progress': 0,
                    'total_time_spent': 0
                },
                'recent_progress': []
            }

    async def get_content_analytics(self, content_id: str) -> Dict[str, Any]:
        """Get analytics for specific content"""
        try:
            # Get content analytics
            query = """
                SELECT
                    COUNT(DISTINCT user_id) as total_users,
                    AVG(progress) as avg_progress,
                    AVG(time_spent) as avg_time_spent,
                    COUNT(CASE WHEN progress = 100 THEN 1 END) as completed_count
                FROM content_progress
                WHERE content_id = $1
            """
            analytics = await self.db_manager.neon_connector.execute_query(query, content_id)
            result = dict(analytics[0]) if analytics else {
                'total_users': 0,
                'avg_progress': 0,
                'avg_time_spent': 0,
                'completed_count': 0
            }

            return result
        except Exception as e:
            print(f"Error getting content analytics: {str(e)}")
            return {
                'total_users': 0,
                'avg_progress': 0,
                'avg_time_spent': 0,
                'completed_count': 0
            }

    async def track_user_interaction(self, user_id: str, content_id: str, interaction_type: str, details: Dict[str, Any] = None) -> bool:
        """Track user interactions with content"""
        try:
            insert_query = """
                INSERT INTO user_interactions (
                    user_id, content_id, interaction_type, details, created_at
                ) VALUES ($1, $2, $3, $4, $5)
            """
            await self.db_manager.neon_connector.execute_command(
                insert_query,
                user_id,
                content_id,
                interaction_type,
                details or {},
                datetime.utcnow()
            )
            return True
        except Exception as e:
            print(f"Error tracking user interaction: {str(e)}")
            return False

# Global instance
learning_analytics_service = LearningAnalyticsService(DatabaseManager())

@router.post("/progress/track")
async def track_progress(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Track user progress on content"""
    user_id = current_user['sub']
    content_id = data.get('content_id')
    progress = data.get('progress', 0)
    time_spent = data.get('time_spent', 0)

    if not content_id:
        raise HTTPException(status_code=400, detail="content_id is required")

    success = await learning_analytics_service.track_content_progress(
        user_id, content_id, progress, time_spent
    )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to track progress")

    return {"message": "Progress tracked successfully"}

@router.get("/progress")
async def get_progress(current_user: dict = Depends(get_current_user)):
    """Get user's learning progress"""
    progress = await learning_analytics_service.get_user_progress(current_user['sub'])
    return progress

@router.get("/analytics/content/{content_id}")
async def get_content_analytics(content_id: str, current_user: dict = Depends(get_current_user)):
    """Get analytics for specific content"""
    analytics = await learning_analytics_service.get_content_analytics(content_id)
    return analytics

@router.post("/interactions/track")
async def track_interaction(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Track user interaction with content"""
    user_id = current_user['sub']
    content_id = data.get('content_id')
    interaction_type = data.get('interaction_type')

    if not content_id or not interaction_type:
        raise HTTPException(status_code=400, detail="content_id and interaction_type are required")

    success = await learning_analytics_service.track_user_interaction(
        user_id, content_id, interaction_type, data.get('details')
    )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to track interaction")

    return {"message": "Interaction tracked successfully"}