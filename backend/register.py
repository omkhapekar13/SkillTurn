from datetime import datetime
from typing import Literal
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from CRUD import add_user, retrieve_user, User
from database import users_collection
from login import get_password_hash, UserPublic

router = APIRouter()


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    password: str
    # Public self-registration must not allow creating admin accounts.
    role: Literal["student", "faculty", "recruiter"]


@router.post("/register", response_model=UserPublic)
async def register(user_in: UserCreate):
    username = user_in.username.strip()
    email = user_in.email.strip().lower()

    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is required"
        )

    if len(user_in.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters"
        )

    # Check if username already exists
    if retrieve_user(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Check if email already exists
    if users_collection.find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    hashed_password = get_password_hash(user_in.password)

    user_data = User(
        username=username,
        email=email,
        full_name=user_in.full_name.strip(),
        hashed_password=hashed_password,
        role=user_in.role,
        is_active=True,
        is_verified=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    new_user = add_user(user_data)
    return new_user
