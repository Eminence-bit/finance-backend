"""
User API endpoints with RBAC enforcement.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_admin, require_analyst
from app.core.errors import NotFoundError, ConflictError
from app.models.models import User
from app.schemas.schemas import UserCreate, UserResponse, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    current_user: User = Depends(require_admin()),
    db: Session = Depends(get_db),
):
    """Create a new user (ADMIN only)."""
    try:
        return user_service.create_user(db, user)
    except ValueError as e:
        raise ConflictError(str(e))


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific user (authenticated users only)."""
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise NotFoundError("User", user_id)
    return user


@router.get("/")
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_admin()),
    db: Session = Depends(get_db),
):
    """List all users (ADMIN only)."""
    result = user_service.list_users_with_count(db, skip=skip, limit=limit)
    return {
        "data": result["data"],
        "total": result["total"],
        "limit": limit,
        "offset": skip,
    }


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(require_analyst()),
    db: Session = Depends(get_db),
):
    """Update user details (ANALYST and above)."""
    try:
        return user_service.update_user(db, user_id, user_update)
    except ValueError as e:
        raise NotFoundError("User", user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    current_user: User = Depends(require_admin()),
    db: Session = Depends(get_db),
):
    """Delete a user (ADMIN only)."""
    try:
        user_service.delete_user(db, user_id)
    except ValueError as e:
        raise NotFoundError("User", user_id)
