from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import jwt as pyjwt
import bcrypt
from bson import ObjectId

from app.core.config import settings
from app.core.database import get_user_collection

router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


# Pydantic models
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str  # "teacher" or "student"
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "password": "SecurePassword123",
                "role": "student"
            }
        }


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@example.com",
                "password": "SecurePassword123"
            }
        }


class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict


class User(BaseModel):
    id: str
    name: str
    email: str
    role: str
    created_at: datetime
    is_active: bool = True


# Utility functions
def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def create_access_token(data: dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return pyjwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Verify JWT token and return user data"""
    try:
        payload = pyjwt.decode(credentials.credentials, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except pyjwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except pyjwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


async def get_current_user(token_data: dict = Depends(verify_token)) -> dict:
    """Get current user from token"""
    users_collection = await get_user_collection()
    user = await users_collection.find_one({"_id": ObjectId(token_data["user_id"])})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user"
        )
    
    # Convert ObjectId to string
    user["id"] = str(user["_id"])
    user.pop("_id", None)
    user.pop("password", None)  # Remove password from response
    
    return user


# Authentication endpoints
@router.post("/register", response_model=Token)
async def register_user(user_data: UserRegister):
    """Register a new user"""
    print(f"Registration attempt for: {user_data.email}")  # Debug log
    
    users_collection = await get_user_collection()
    
    # Check if user already exists
    existing_user = await users_collection.find_one({"email": user_data.email})
    if existing_user:
        print(f"User already exists: {user_data.email}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Validate role
    if user_data.role not in ["teacher", "student"]:
        print(f"Invalid role: {user_data.role}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be either 'teacher' or 'student'"
        )
    
    # Validate password length
    if len(user_data.password) < 8:
        print(f"Password too short for user: {user_data.email}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user document
    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "password": hashed_password,
        "role": user_data.role,
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Insert user
    result = await users_collection.insert_one(user_doc)
    user_id = str(result.inserted_id)
    
    print(f"User created successfully: {user_data.email} with ID: {user_id}")  # Debug log
    
    # Create access token
    token_data = {"user_id": user_id, "email": user_data.email, "role": user_data.role}
    access_token = create_access_token(token_data)
    
    # Return token and user info
    user_info = {
        "id": user_id,
        "name": user_data.name,
        "email": user_data.email,
        "role": user_data.role,
        "created_at": user_doc["created_at"],
        "is_active": True
    }
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_info
    }


@router.post("/login", response_model=Token)
async def login_user(credentials: UserLogin):
    """Login user"""
    print(f"Login attempt for: {credentials.email}")  # Debug log
    
    users_collection = await get_user_collection()
    
    # Find user by email
    user = await users_collection.find_one({"email": credentials.email})
    if not user:
        print(f"User not found: {credentials.email}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.get("is_active", True):
        print(f"Inactive user: {credentials.email}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Verify password
    if not verify_password(credentials.password, user["password"]):
        print(f"Invalid password for user: {credentials.email}")  # Debug log
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Update last login
    await users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    
    print(f"User logged in successfully: {credentials.email}")  # Debug log
    
    # Create access token
    token_data = {
        "user_id": str(user["_id"]),
        "email": user["email"],
        "role": user["role"]
    }
    access_token = create_access_token(token_data)
    
    # Return token and user info
    user_info = {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "created_at": user["created_at"],
        "is_active": user["is_active"]
    }
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_info
    }


@router.get("/me", response_model=User)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return current_user


@router.post("/logout")
async def logout_user():
    """Logout user (client should remove token)"""
    return {"message": "Successfully logged out"}


@router.get("/verify")
async def verify_user_token(current_user: dict = Depends(get_current_user)):
    """Verify if token is valid and return user info"""
    return {"valid": True, "user": current_user}