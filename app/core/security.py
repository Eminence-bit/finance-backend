"""
Security and RBAC (Role-Based Access Control) utilities.
"""
from typing import Optional
from fastapi import Depends, Header
from sqlalchemy.orm import Session
from app.core.config import UserRole
from app.core.database import get_db
from app.core.errors import UnauthorizedError, ForbiddenError
from app.models.models import User


async def get_current_user(
    x_user_id: Optional[int] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    """
    Get current user from X-User-Id header.
    
    Args:
        x_user_id: User ID from request header
        db: Database session
        
    Returns:
        User object from database
        
    Raises:
        UnauthorizedError: If header missing or user not found
    """
    if x_user_id is None:
        raise UnauthorizedError("X-User-Id header is required")
    
    user = db.query(User).filter(User.id == x_user_id).first()
    if not user:
        raise UnauthorizedError(f"User with ID {x_user_id} not found")
    
    if not user.is_active:
        raise UnauthorizedError("User account is inactive")
    
    return user


def require_role(*allowed_roles: UserRole):
    """
    Dependency factory to check if user has required role.
    
    Args:
        allowed_roles: Variable number of allowed UserRole values
        
    Returns:
        Dependency function that validates role
        
    Usage:
        @router.post("/")
        def create(current_user: User = Depends(require_role(UserRole.ADMIN))):
            ...
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            role_names = ", ".join([r.value for r in allowed_roles])
            raise ForbiddenError(f"Required role(s): {role_names}")
        return current_user
    return role_checker


def require_viewer():
    """Dependency: User must be VIEWER, ANALYST, or ADMIN (any authenticated user)."""
    return require_role(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN)


def require_analyst():
    """Dependency: User must be ANALYST or ADMIN."""
    return require_role(UserRole.ANALYST, UserRole.ADMIN)


def require_admin():
    """Dependency: User must be ADMIN."""
    return require_role(UserRole.ADMIN)


# Role permission mappings (informational, actual enforcement via dependencies)
ROLE_PERMISSIONS = {
    UserRole.VIEWER: {
        "read_records": True,
        "create_records": False,
        "update_records": False,
        "delete_records": False,
        "view_analytics": False,
        "manage_users": False,
    },
    UserRole.ANALYST: {
        "read_records": True,
        "create_records": True,
        "update_records": True,
        "delete_records": False,
        "view_analytics": True,
        "manage_users": False,
    },
    UserRole.ADMIN: {
        "read_records": True,
        "create_records": True,
        "update_records": True,
        "delete_records": True,
        "view_analytics": True,
        "manage_users": True,
    },
}
