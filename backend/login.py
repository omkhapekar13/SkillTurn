from fastapi import Depends, APIRouter, HTTPException, status, BackgroundTasks, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from CRUD import retrieve_user, User  # Import from our new CRUD module
from typing import Optional, Literal
import hashlib
import hmac
import os
import re
import secrets
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path(__file__).parent.parent / ".env")

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is missing. Please define it in your .env file.")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str or None = None

# Define a Public User model that doesn't include the hashed_password
class UserPublic(BaseModel):
    id: Optional[str] = None
    username: str
    email: EmailStr
    full_name: str
    role: Literal["student", "faculty", "admin", "recruiter"]
    is_active: bool = True
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True # updated from orm_mode for Pydantic v2 if needed, but keeping simple

class UserInDB(User):
    hashed_password: str


pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

router = APIRouter()


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


async def authenticate_user(username: str, password: str):
    # Use CRUD operation
    user = retrieve_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta or None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credential_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                         detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credential_exception

        token_data = TokenData(username=username)
    except JWTError:
        raise credential_exception

    user = retrieve_user(username=token_data.username)
    if user is None:
        raise credential_exception

    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    return current_user


@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username.strip()
    user = retrieve_user(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Username does not exist",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users/me/", response_model=UserPublic)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user


# ═══════════════════════════════════════════════════════════════════════════
#  OTP PASSWORD RESET (Gmail SMTP + MongoDB TTL + Rate Limits)
# ═══════════════════════════════════════════════════════════════════════════
OTP_EXPIRE_MINUTES = 10
OTP_COOLDOWN_SECONDS = 60
OTP_MAX_PER_EMAIL_HOUR = 5
OTP_MAX_PER_IP_HOUR = 10
OTP_MAX_VERIFY_ATTEMPTS = 5
_otp_indexes_ready = False


def _ensure_otp_indexes():
    global _otp_indexes_ready
    if _otp_indexes_ready:
        return
    from database import password_resets_collection, otp_rate_limits_collection
    password_resets_collection.create_index("expires_at", expireAfterSeconds=0)
    password_resets_collection.create_index("email", unique=True)
    otp_rate_limits_collection.create_index("expires_at", expireAfterSeconds=0)
    otp_rate_limits_collection.create_index("key")
    _otp_indexes_ready = True


def _hash_otp(email: str, otp: str) -> str:
    return hmac.new(
        SECRET_KEY.encode("utf-8"),
        f"{email}:{otp}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str
    new_password: str
    username: Optional[str] = None


@router.post("/forgot-password")
async def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    background_tasks: BackgroundTasks,
):
    from database import users_collection, password_resets_collection, otp_rate_limits_collection
    from email_utils import send_otp_email, is_smtp_configured

    if not is_smtp_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is not configured on the server."
        )

    _ensure_otp_indexes()

    now = datetime.now(timezone.utc)
    one_hour_ago = now - timedelta(hours=1)
    client_ip = request.client.host if request.client else "unknown"
    email = payload.email.strip().lower()

    # 1. Per-IP hourly rate limit (prevents bot spamming across many emails)
    ip_key = f"ip:{client_ip}"
    ip_count = otp_rate_limits_collection.count_documents({
        "key": ip_key,
        "created_at": {"$gte": one_hour_ago},
    })
    if ip_count >= OTP_MAX_PER_IP_HOUR:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many reset requests from this network. Please try again later."
        )

    otp_rate_limits_collection.insert_one({
        "key": ip_key,
        "created_at": now,
        "expires_at": now + timedelta(hours=1),
    })

    generic_response = {
        "message": "If an account with that email exists, a 6-digit OTP has been sent.",
        "cooldown_seconds": OTP_COOLDOWN_SECONDS,
        "expires_in_minutes": OTP_EXPIRE_MINUTES,
    }

    # 2. Look up user(s) matching email (return generic 200 if missing to prevent email enumeration)
    matching_users = list(users_collection.find({"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}}))
    if not matching_users:
        return generic_response
    user = matching_users[0]
    matching_usernames = [u.get("username") for u in matching_users if u.get("username")]

    # 3. Per-email resend cooldown (60s) & hourly cap (5/hour)
    email_key = f"email:{email}"
    recent_email_hits = otp_rate_limits_collection.count_documents({
        "key": email_key,
        "created_at": {"$gte": one_hour_ago},
    })
    if recent_email_hits >= OTP_MAX_PER_EMAIL_HOUR:
        return generic_response

    existing = password_resets_collection.find_one({"email": email})
    if existing:
        created_at = existing.get("created_at")
        if created_at is not None:
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            if (now - created_at).total_seconds() < OTP_COOLDOWN_SECONDS:
                return generic_response

    # 4. Generate & store hashed OTP (one active OTP per email)
    otp = f"{secrets.randbelow(1_000_000):06d}"
    otp_hash = _hash_otp(email, otp)

    password_resets_collection.update_one(
        {"email": email},
        {"$set": {
            "email": email,
            "user_id": str(user["_id"]),
            "otp_hash": otp_hash,
            "attempts": 0,
            "created_at": now,
            "expires_at": now + timedelta(minutes=OTP_EXPIRE_MINUTES),
        }},
        upsert=True,
    )

    otp_rate_limits_collection.insert_one({
        "key": email_key,
        "created_at": now,
        "expires_at": now + timedelta(hours=1),
    })

    # 5. Send email asynchronously so response returns immediately
    recipient_email = user.get("email") or email
    background_tasks.add_task(send_otp_email, recipient_email, otp, OTP_EXPIRE_MINUTES, matching_usernames)

    return generic_response


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest):
    from database import users_collection, password_resets_collection

    _ensure_otp_indexes()

    email = payload.email.strip().lower()
    otp = payload.otp.strip()

    if not re.fullmatch(r"\d{6}", otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP must be a 6-digit number"
        )

    if len(payload.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters"
        )

    record = password_resets_collection.find_one({"email": email})
    if not record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP. Please request a new code."
        )

    now = datetime.now(timezone.utc)
    expires_at = record.get("expires_at")
    if expires_at is not None:
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if now > expires_at:
            password_resets_collection.delete_one({"_id": record["_id"]})
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP has expired. Please request a new code."
            )

    attempts = int(record.get("attempts", 0))
    if attempts >= OTP_MAX_VERIFY_ATTEMPTS:
        password_resets_collection.delete_one({"_id": record["_id"]})
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please request a new OTP."
        )

    expected_hash = record.get("otp_hash", "")
    provided_hash = _hash_otp(email, otp)
    if not hmac.compare_digest(expected_hash, provided_hash):
        new_attempts = attempts + 1
        if new_attempts >= OTP_MAX_VERIFY_ATTEMPTS:
            password_resets_collection.delete_one({"_id": record["_id"]})
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed attempts. Please request a new OTP."
            )
        password_resets_collection.update_one(
            {"_id": record["_id"]},
            {"$set": {"attempts": new_attempts}}
        )
        remaining = OTP_MAX_VERIFY_ATTEMPTS - new_attempts
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid OTP. {remaining} attempt(s) remaining."
        )

    email_query = {"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}}
    target_username = (payload.username or "").strip()
    if target_username:
        query = {**email_query, "username": target_username}
        target_users = list(users_collection.find(query))
        if not target_users:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Username '{target_username}' does not exist for this email"
            )
    else:
        query = email_query
        target_users = list(users_collection.find(query))
        if not target_users:
            password_resets_collection.delete_one({"_id": record["_id"]})
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP. Please request a new code."
            )

    new_hash = get_password_hash(payload.new_password)
    users_collection.update_many(
        query,
        {"$set": {
            "hashed_password": new_hash,
            "updated_at": now,
        }}
    )
    updated_usernames = [u.get("username") for u in target_users if u.get("username")]

    # Single-use OTP: delete immediately after password change
    password_resets_collection.delete_one({"_id": record["_id"]})

    return {
        "message": f"Password updated for: {', '.join(updated_usernames)}",
        "updated_usernames": updated_usernames,
    }
