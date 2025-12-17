"""
Personalized learning paths based on user background
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends

from src.database.database_manager import DatabaseManager
from src.auth.auth_service import get_current_user
from .user_profile_service import user_profile_service

router = APIRouter()

class LearningPathService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def get_default_learning_paths(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get default learning paths based on user backgrounds"""
        return {
            "beginner": [
                {"title": "Introduction to Physical AI", "content_ids": ["intro-ai", "embodied-intelligence"]},
                {"title": "Basic Robotics Concepts", "content_ids": ["robotics-basics", "kinematics"]},
                {"title": "Simple Control Systems", "content_ids": ["control-basics", "feedback-control"]}
            ],
            "intermediate": [
                {"title": "Advanced Physical AI", "content_ids": ["simulation-methods", "learning-from-physics"]},
                {"title": "Humanoid Design Principles", "content_ids": ["dynamics", "actuation"]},
                {"title": "Control Systems", "content_ids": ["control-systems", "balance-control"]}
            ],
            "advanced": [
                {"title": "Complex Control Systems", "content_ids": ["locomotion", "manipulation"]},
                {"title": "AI Control Methods", "content_ids": ["reinforcement-learning", "planning"]},
                {"title": "Perception Systems", "content_ids": ["vision-systems", "tactile-sensing"]}
            ],
            "general": [
                {"title": "Physical AI Fundamentals", "content_ids": ["intro-ai", "embodied-intelligence", "simulation-methods"]},
                {"title": "Robotics Basics", "content_ids": ["kinematics", "dynamics", "control-basics"]},
                {"title": "Advanced Topics", "content_ids": ["reinforcement-learning", "perception", "evaluation"]}
            ]
        }

    async def get_personalized_learning_path(self, user_id: str) -> List[Dict[str, Any]]:
        """Get personalized learning path for a user based on their background"""
        # Get user's background from profile
        profile = await user_profile_service.get_user_profile(user_id)
        user_background = profile.get('background', 'general') if profile else 'general'

        # Get user's progress to adapt the learning path
        query = """
            SELECT content_id, progress
            FROM content_progress
            WHERE user_id = $1
            ORDER BY updated_at DESC
        """
        user_progress = await self.db_manager.neon_connector.execute_query(query, user_id)

        # Get default learning paths
        default_paths = self.get_default_learning_paths()

        # Select appropriate path based on user background
        path_key = user_background if user_background in default_paths else 'general'
        base_path = default_paths[path_key]

        # Enhance path with completion status
        enhanced_path = []
        for path_item in base_path:
            completed_content = 0
            total_content = len(path_item['content_ids'])

            for content_id in path_item['content_ids']:
                progress_item = next((p for p in user_progress if p['content_id'] == content_id), None)
                if progress_item and progress_item['progress'] >= 100:
                    completed_content += 1

            enhanced_path.append({
                **path_item,
                'completed_content': completed_content,
                'total_content': total_content,
                'completion_percentage': (completed_content / total_content) * 100 if total_content > 0 else 0
            })

        return enhanced_path

    async def create_custom_learning_path(self, user_id: str, path_name: str, content_ids: List[str]) -> bool:
        """Create a custom learning path for a user"""
        try:
            insert_query = """
                INSERT INTO custom_learning_paths (
                    user_id, name, content_ids, created_at, updated_at
                ) VALUES ($1, $2, $3, $4, $5)
            """
            await self.db_manager.neon_connector.execute_command(
                insert_query,
                user_id,
                path_name,
                content_ids,
                datetime.utcnow(),
                datetime.utcnow()
            )
            return True
        except Exception as e:
            print(f"Error creating custom learning path: {str(e)}")
            return False

    async def get_user_learning_paths(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all learning paths for a user (both personalized and custom)"""
        try:
            # Get custom learning paths
            custom_query = """
                SELECT * FROM custom_learning_paths
                WHERE user_id = $1
                ORDER BY created_at DESC
            """
            custom_paths = await self.db_manager.neon_connector.execute_query(custom_query, user_id)

            # Get personalized learning path
            personalized_path = await self.get_personalized_learning_path(user_id)

            return {
                'personalized_path': personalized_path,
                'custom_paths': [dict(row) for row in custom_paths]
            }
        except Exception as e:
            print(f"Error getting user learning paths: {str(e)}")
            return {
                'personalized_path': [],
                'custom_paths': []
            }

# Global instance
learning_path_service = LearningPathService(DatabaseManager())

@router.get("/learning-path")
async def get_learning_path(current_user: dict = Depends(get_current_user)):
    """Get user's personalized learning path"""
    path = await learning_path_service.get_user_learning_paths(current_user['sub'])
    return path

@router.post("/learning-path/custom")
async def create_custom_learning_path(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a custom learning path"""
    user_id = current_user['sub']
    path_name = data.get('name')
    content_ids = data.get('content_ids', [])

    if not path_name or not content_ids:
        raise HTTPException(status_code=400, detail="name and content_ids are required")

    success = await learning_path_service.create_custom_learning_path(
        user_id, path_name, content_ids
    )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to create custom learning path")

    return {"message": "Custom learning path created successfully"}