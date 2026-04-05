"""
Business logic for user operations.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models.models import User
from app.schemas.schemas import UserCreate, UserUpdate
from app.core.config import UserRole
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password."""
    return pwd_context.verify(plain_password, hashed_password)


def get_user_by_id(db: Session, user_id: int) -> User:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> User:
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> User:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def list_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    """List all users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def list_users_with_count(db: Session, skip: int = 0, limit: int = 100):
    """List users and total count for pagination."""
    total = db.query(func.count(User.id)).scalar() or 0
    users = list_users(db, skip=skip, limit=limit)
    return {"data": users, "total": total}


def create_user(db: Session, user: UserCreate) -> User:
    """Create a new user."""
    # Check if user already exists
    if get_user_by_username(db, user.username):
        raise ValueError(f"Username '{user.username}' already exists")
    if get_user_by_email(db, user.email):
        raise ValueError(f"Email '{user.email}' already exists")

    # Create user
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password),
        role=user.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
    """Update user details."""
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        raise ValueError(f"User with ID {user_id} not found")

    if user_update.email:
        # Check if email is already taken
        existing = get_user_by_email(db, user_update.email)
        if existing and existing.id != user_id:
            raise ValueError(f"Email '{user_update.email}' already exists")
        db_user.email = user_update.email

    if user_update.role:
        db_user.role = user_update.role

    if user_update.is_active is not None:
        db_user.is_active = user_update.is_active

    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete user."""
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        raise ValueError(f"User with ID {user_id} not found")

    db.delete(db_user)
    db.commit()
    return True
