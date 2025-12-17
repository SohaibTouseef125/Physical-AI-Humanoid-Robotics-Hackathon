"""
User registration and login flows
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from datetime import datetime
import hashlib
import secrets

from src.models.user import User
from src.database.database_manager import DatabaseManager
from .auth_service import auth_service

router = APIRouter()

class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    background: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str

class UserRegistrationService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    async def register_user(self, email: str, password: str, name: str, background: Optional[str] = None):
        """Register a new user"""
        # Check if user already exists
        existing_user = await self.db_manager.get_user_by_email(email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )

        # Hash the password
        salt = secrets.token_hex(16)
        hashed_password = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        hashed_password_hex = hashed_password.hex()

        # Create new user
        user_data = {
            'id': secrets.token_urlsafe(16),
            'email': email,
            'hashed_password': hashed_password_hex,
            'salt': salt,
            'name': name,
            'background': background,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

        user = User(**user_data)
        await self.db_manager.create_user(user)
        return user

    async def authenticate_user(self, email: str, password: str):
        """Authenticate user credentials"""
        user = await self.db_manager.get_user_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        # Hash the provided password with the stored salt
        salt = user.salt
        hashed_password = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        hashed_password_hex = hashed_password.hex()

        # Compare with stored hash
        if hashed_password_hex != user.hashed_password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        return user

# Create service instance
user_registration_service = UserRegistrationService(DatabaseManager())

@router.post("/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    """Register a new user"""
    user = await user_registration_service.register_user(
        request.email,
        request.password,
        request.name,
        request.background
    )

    # Create access token
    access_token_data = {
        "sub": user.id,
        "email": user.email,
        "name": user.name
    }
    access_token = auth_service.create_access_token(access_token_data)

    return AuthResponse(
        access_token=access_token,
        user_id=user.id,
        email=user.email
    )

@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    """Login with email and password"""
    user = await user_registration_service.authenticate_user(
        request.email,
        request.password
    )

    # Create access token
    access_token_data = {
        "sub": user.id,
        "email": user.email,
        "name": user.name
    }
    access_token = auth_service.create_access_token(access_token_data)

    return AuthResponse(
        access_token=access_token,
        user_id=user.id,
        email=user.email
    )