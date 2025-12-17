"""
User profile system with background information
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends

from src.models.user import User
from src.models.personalization import PersonalizationProfile
from src.database.database_manager import DatabaseManager
from src.auth.auth_service import get_current_user

router = APIRouter()

class UserProfileService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile information"""
        user = await self.db_manager.get_user_by_id(user_id)
        if not user:
            return None

        return {
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'background': user.background,
            'created_at': user.created_at,
            'updated_at': user.updated_at
        }

    async def update_user_profile(self, user_id: str, **kwargs) -> bool:
        """Update user profile information"""
        allowed_fields = ['name', 'background']
        update_data = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not update_data:
            return False

        return await self.db_manager.update_user(user_id, **update_data)

    async def create_personalization_profile(self, user_id: str, background: str, preferences: Dict[str, Any]) -> bool:
        """Create or update personalization profile for a user"""
        try:
            # Check if profile already exists
            existing_profile = await self.get_personalization_profile(user_id)
            if existing_profile:
                # Update existing profile
                return await self.update_personalization_profile(user_id, **preferences)

            # Create new profile
            profile_data = {
                'user_id': user_id,
                'background': background,
                'preferences': preferences,
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }

            query = """
                INSERT INTO personalization_profiles (
                    user_id, background, preferences, created_at, updated_at
                ) VALUES ($1, $2, $3, $4, $5)
            """
            await self.db_manager.neon_connector.execute_command(
                query,
                profile_data['user_id'],
                profile_data['background'],
                profile_data['preferences'],
                profile_data['created_at'],
                profile_data['updated_at']
            )
            return True
        except Exception as e:
            print(f"Error creating personalization profile: {str(e)}")
            return False

    async def get_personalization_profile(self, user_id: str) -> Optional[PersonalizationProfile]:
        """Get user's personalization profile"""
        try:
            query = "SELECT * FROM personalization_profiles WHERE user_id = $1"
            result = await self.db_manager.neon_connector.execute_query(query, user_id)
            if result:
                profile_data = dict(result[0])
                return PersonalizationProfile(**profile_data)
            return None
        except Exception as e:
            print(f"Error getting personalization profile: {str(e)}")
            return None

    async def update_personalization_profile(self, user_id: str, **kwargs) -> bool:
        """Update user's personalization profile"""
        try:
            # Build dynamic update query
            set_parts = []
            values = []
            for key, value in kwargs.items():
                if key in ['background', 'preferences', 'updated_at']:
                    set_parts.append(f"{key} = ${len(values) + 1}")
                    values.append(value)

            if not set_parts:
                return False

            # Add updated_at timestamp if not already included
            if 'updated_at' not in kwargs:
                set_parts.append("updated_at = $" + str(len(values) + 1))
                values.append(datetime.utcnow())

            set_clause = ", ".join(set_parts)
            query = f"UPDATE personalization_profiles SET {set_clause} WHERE user_id = ${len(values)}"

            # Add user_id to values list
            values.append(user_id)

            await self.db_manager.neon_connector.execute_command(query, *values)
            return True
        except Exception as e:
            print(f"Error updating personalization profile: {str(e)}")
            return False

# Global instance
user_profile_service = UserProfileService(DatabaseManager())

@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    """Get current user's profile"""
    profile = await user_profile_service.get_user_profile(current_user['sub'])
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")

    return profile

@router.put("/profile")
async def update_profile(
    profile_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user's profile"""
    success = await user_profile_service.update_user_profile(
        current_user['sub'],
        **profile_data
    )

    if not success:
        raise HTTPException(status_code=400, detail="Invalid profile data")

    return {"message": "Profile updated successfully"}

@router.get("/personalization")
async def get_personalization(current_user: dict = Depends(get_current_user)):
    """Get user's personalization profile"""
    profile = await user_profile_service.get_personalization_profile(current_user['sub'])
    if not profile:
        return {}

    return profile

@router.put("/personalization")
async def update_personalization(
    personalization_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user's personalization profile"""
    user_id = current_user['sub']

    # Get user background if not provided
    background = personalization_data.get('background')
    if not background:
        user_profile = await user_profile_service.get_user_profile(user_id)
        background = user_profile.get('background', 'general')

    success = await user_profile_service.create_personalization_profile(
        user_id,
        background,
        personalization_data.get('preferences', {})
    )

    if not success:
        raise HTTPException(status_code=400, detail="Failed to update personalization")

    return {"message": "Personalization profile updated successfully"}