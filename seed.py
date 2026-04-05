from datetime import datetime
from app.core.database import init_db, SessionLocal
from app.models.models import User
from app.schemas.schemas import FinancialRecordCreate, UserCreate
from app.services.user_service import create_user
from app.services.record_service import create_record
from app.core.config import UserRole


def get_or_create_user(db, username: str, email: str, password: str, role: UserRole):
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return existing
    user_data = UserCreate(
        username=username,
        email=email,
        password=password,
        role=role,
    )
    return create_user(db, user_data)


def seed():
    init_db()
    db = SessionLocal()
    try:
        admin = get_or_create_user(db, "admin", "admin@example.com", "adminpass", UserRole.ADMIN)
        analyst = get_or_create_user(db, "analyst", "analyst@example.com", "analystpass", UserRole.ANALYST)
        viewer = get_or_create_user(db, "viewer", "viewer@example.com", "viewerpass", UserRole.VIEWER)

        sample_records = [
            (admin.id, 1200.0, "Consulting", "income", "Consulting fee"),
            (analyst.id, 80.0, "groceries", "expense", "Weekly groceries"),
            (analyst.id, 250.0, "software", "expense", "SaaS tools"),
            (analyst.id, 3000.0, "salary", "income", "Monthly salary"),
            (viewer.id, 45.0, "coffee", "expense", "Team coffee"),
            (viewer.id, 150.0, "subscriptions", "expense", "Subscriptions"),
            (viewer.id, 600.0, "freelance", "income", "Freelance work"),
            (admin.id, 195.0, "travel", "expense", "Client travel"),
            (admin.id, 65.0, "dining", "expense", "Team dinner"),
            (analyst.id, 95.0, "office", "expense", "Office supplies"),
        ]

        for user_id, amount, category, transaction_type, description in sample_records:
            record = FinancialRecordCreate(
                amount=amount,
                category=category,
                description=description,
                transaction_type=transaction_type,
                transaction_date=datetime.utcnow(),
            )
            try:
                create_record(db, user_id, record)
            except Exception:
                continue

        print("Seed data completed:")
        print(f"- admin={admin.username} ({admin.id})")
        print(f"- analyst={analyst.username} ({analyst.id})")
        print(f"- viewer={viewer.username} ({viewer.id})")
        print("- 10+ financial records added")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
