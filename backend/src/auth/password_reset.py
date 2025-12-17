"""
Password reset and account recovery system
"""
from typing import Optional
import secrets
import hashlib
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from src.database.database_manager import DatabaseManager
from src.models.user import User

router = APIRouter()

class PasswordResetRequest(BaseModel):
    email: str

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

class PasswordResetService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        # In memory storage for reset tokens (in production, use database)
        self.reset_tokens = {}
        self.token_expiry = 3600  # 1 hour

    def generate_reset_token(self, user_id: str) -> str:
        """Generate a secure password reset token"""
        token = secrets.token_urlsafe(32)
        expiry_time = datetime.utcnow() + timedelta(seconds=self.token_expiry)

        self.reset_tokens[token] = {
            'user_id': user_id,
            'expires_at': expiry_time
        }

        return token

    def validate_reset_token(self, token: str) -> Optional[str]:
        """Validate a password reset token and return user_id if valid"""
        if token not in self.reset_tokens:
            return None

        token_data = self.reset_tokens[token]
        if datetime.utcnow() > token_data['expires_at']:
            # Token expired, remove it
            del self.reset_tokens[token]
            return None

        return token_data['user_id']

    def consume_reset_token(self, token: str) -> bool:
        """Consume a reset token after use"""
        if token in self.reset_tokens:
            del self.reset_tokens[token]
            return True
        return False

    def hash_password(self, password: str, salt: str) -> str:
        """Hash a password with salt"""
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000).hex()

    async def send_reset_email(self, email: str, reset_token: str) -> bool:
        """Send password reset email (placeholder implementation)"""
        # In a real implementation, this would send an actual email
        # For now, we'll just print to console as a placeholder
        print(f"Password reset email would be sent to {email} with token {reset_token}")
        # In production, use a proper email service like SendGrid, AWS SES, etc.
        return True

password_reset_service = PasswordResetService(DatabaseManager())

@router.post("/password-reset-request")
async def request_password_reset(request: PasswordResetRequest):
    """Request a password reset"""
    # Find user by email
    user = await password_reset_service.db_manager.get_user_by_email(request.email)
    if not user:
        # Don't reveal if email exists to prevent enumeration
        return {"message": "If the email exists, a reset link has been sent to it."}

    # Generate reset token
    reset_token = password_reset_service.generate_reset_token(user.id)

    # Send reset email
    success = await password_reset_service.send_reset_email(request.email, reset_token)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send reset email"
        )

    return {"message": "If the email exists, a reset link has been sent to it."}

@router.post("/password-reset-confirm")
async def confirm_password_reset(request: PasswordResetConfirm):
    """Confirm password reset with token"""
    # Validate token
    user_id = password_reset_service.validate_reset_token(request.token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    # Get user to access salt
    user = await password_reset_service.db_manager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Hash new password
    new_hashed_password = password_reset_service.hash_password(request.new_password, user.salt)

    # Update user's password
    update_success = await password_reset_service.db_manager.update_user(
        user_id,
        hashed_password=new_hashed_password
    )

    if not update_success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update password"
        )

    # Consume the token
    password_reset_service.consume_reset_token(request.token)

    return {"message": "Password has been reset successfully"}