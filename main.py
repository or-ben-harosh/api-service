"""Main API Service Entry Point."""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import RedirectResponse
from typing import Optional, Annotated
import logging

from auth import hash_password, verify_password, validate_email, create_session_token
from database import Database
from models import User, Session
from schemas import (
    RegisterRequest, RegisterResponse, LoginRequest, LoginResponse,
    ProfileResponse, UpdateProfileRequest, UserResponse, UsersListResponse,
    MessageResponse, HealthResponse
)
from config import get_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="API Service",
    description="A production-ready REST API service with authentication and user management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

config = get_config()

# Initialize database
db = Database()


async def get_current_user(authorization: Annotated[str | None, Header()] = None) -> int:
    """Dependency to get current authenticated user."""
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization token provided")

    # Remove 'Bearer ' prefix if present
    token = authorization
    if token.startswith('Bearer '):
        token = token[7:]

    session = db.get_session_by_token(token)
    if not session or not session.is_valid():
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return session.user_id


@app.get("/", include_in_schema=False)
async def root():
    """Redirect root to API documentation."""
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "api-service",
        "version": "1.0.0"
    }


@app.post("/api/register", response_model=RegisterResponse, status_code=201, tags=["Authentication"])
async def register(request: RegisterRequest):
    """Register a new user."""
    email = request.email
    password = request.password
    name = request.name

    # Validate email
    if not validate_email(email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    # Validate password length
    if len(password) < config.MIN_PASSWORD_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Password must be at least {config.MIN_PASSWORD_LENGTH} characters"
        )

    # Check if user already exists
    existing_user = db.get_user_by_email(email)
    if existing_user:
        raise HTTPException(status_code=409, detail="User already exists")

    # Create user
    hashed_password = hash_password(password)
    user = User(email=email, password_hash=hashed_password, name=name)
    user_id = db.create_user(user)

    logger.info(f"New user registered: {email} (ID: {user_id})")

    return {
        "message": "User registered successfully",
        "user_id": user_id
    }


@app.post("/api/login", response_model=LoginResponse, tags=["Authentication"])
async def login(request: LoginRequest):
    """Login and create session."""
    email = request.email
    password = request.password

    # Get user
    user = db.get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Verify password
    if not verify_password(password, user.password_hash):
        logger.warning(f"Failed login attempt for: {email}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Create session
    token = create_session_token(user.id)
    session = Session(user_id=user.id, token=token)
    db.create_session(session)

    logger.info(f"User logged in: {email} (ID: {user.id})")

    return {
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        }
    }


@app.post("/api/logout", response_model=MessageResponse, tags=["Authentication"])
async def logout(
    user_id: Annotated[int, Depends(get_current_user)],
    authorization: Annotated[str | None, Header()] = None
):
    """Logout and invalidate session."""
    if authorization:
        token = authorization.replace('Bearer ', '')
        db.delete_session(token)

    logger.info(f"User logged out: ID {user_id}")

    return {"message": "Logout successful"}


@app.get("/api/profile", response_model=ProfileResponse, tags=["User Profile"])
async def get_profile(user_id: Annotated[int, Depends(get_current_user)]):
    """Get user profile."""
    user = db.get_user_by_id(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }


@app.put("/api/profile", response_model=ProfileResponse, tags=["User Profile"])
async def update_profile(
    request: UpdateProfileRequest,
    user_id: Annotated[int, Depends(get_current_user)]
):
    """Update user profile."""
    user = db.get_user_by_id(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update allowed fields
    if request.name is not None:
        user.name = request.name

    db.update_user(user)

    logger.info(f"Profile updated for user ID: {user_id}")

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }


@app.get("/api/users", response_model=UsersListResponse, tags=["Users"])
async def list_users(user_id: Annotated[int, Depends(get_current_user)]):
    """List all users (protected endpoint)."""
    users = db.get_all_users()

    return {
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "name": u.name,
                "created_at": u.created_at.isoformat() if u.created_at else None
            }
            for u in users
        ],
        "count": len(users)
    }


if __name__ == '__main__':
    import uvicorn
    logger.info("Starting API Service with Uvicorn...")
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
