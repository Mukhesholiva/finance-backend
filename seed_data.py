"""
Seed script to populate the database with sample data.
Run this after starting the application at least once.

Usage: python seed_data.py
"""

import sys
sys.path.insert(0, '.')

from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.financial_record import FinancialRecord, RecordType
from app.utils.security import get_password_hash

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Check if data already exists
    if db.query(User).count() > 0:
        print("Database already has data. Skipping seed.")
        sys.exit(0)

    print("Seeding database...")

    # Create users
    users = [
        User(
            email="admin@finance.com",
            username="admin",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin User",
            role=UserRole.ADMIN,
            is_active=True
        ),
        User(
            email="analyst@finance.com",
            username="analyst",
            hashed_password=get_password_hash("analyst123"),
            full_name="Data Analyst",
            role=UserRole.ANALYST,
            is_active=True
        ),
        User(
            email="viewer@finance.com",
            username="viewer",
            hashed_password=get_password_hash("viewer123"),
            full_name="Report Viewer",
            role=UserRole.VIEWER,
            is_active=True
        ),
    ]

    for user in users:
        db.add(user)
    db.commit()

    print(f"Created {len(users)} users")

    # Get admin user for creating records
    admin = db.query(User).filter(User.username == "admin").first()

    # Create financial records
    today = datetime.utcnow()
    records = [
        # Income records
        FinancialRecord(
            amount=75000.00,
            record_type=RecordType.INCOME,
            category="Salary",
            description="Monthly salary - January",
            date=today - timedelta(days=60),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=75000.00,
            record_type=RecordType.INCOME,
            category="Salary",
            description="Monthly salary - February",
            date=today - timedelta(days=30),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=75000.00,
            record_type=RecordType.INCOME,
            category="Salary",
            description="Monthly salary - March",
            date=today,
            created_by=admin.id
        ),
        FinancialRecord(
            amount=5000.00,
            record_type=RecordType.INCOME,
            category="Freelance",
            description="Side project payment",
            date=today - timedelta(days=45),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=2500.00,
            record_type=RecordType.INCOME,
            category="Investment",
            description="Stock dividends",
            date=today - timedelta(days=15),
            created_by=admin.id
        ),

        # Expense records
        FinancialRecord(
            amount=25000.00,
            record_type=RecordType.EXPENSE,
            category="Rent",
            description="Monthly rent - January",
            date=today - timedelta(days=58),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=25000.00,
            record_type=RecordType.EXPENSE,
            category="Rent",
            description="Monthly rent - February",
            date=today - timedelta(days=28),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=25000.00,
            record_type=RecordType.EXPENSE,
            category="Rent",
            description="Monthly rent - March",
            date=today - timedelta(days=2),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=8000.00,
            record_type=RecordType.EXPENSE,
            category="Groceries",
            description="Monthly groceries",
            date=today - timedelta(days=55),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=7500.00,
            record_type=RecordType.EXPENSE,
            category="Groceries",
            description="Monthly groceries",
            date=today - timedelta(days=25),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=8500.00,
            record_type=RecordType.EXPENSE,
            category="Groceries",
            description="Monthly groceries",
            date=today - timedelta(days=5),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=3000.00,
            record_type=RecordType.EXPENSE,
            category="Utilities",
            description="Electricity bill",
            date=today - timedelta(days=50),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=2800.00,
            record_type=RecordType.EXPENSE,
            category="Utilities",
            description="Electricity bill",
            date=today - timedelta(days=20),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=1500.00,
            record_type=RecordType.EXPENSE,
            category="Transportation",
            description="Fuel expenses",
            date=today - timedelta(days=40),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=12000.00,
            record_type=RecordType.EXPENSE,
            category="Healthcare",
            description="Medical checkup and medicines",
            date=today - timedelta(days=35),
            created_by=admin.id
        ),
        FinancialRecord(
            amount=5000.00,
            record_type=RecordType.EXPENSE,
            category="Entertainment",
            description="Movie and dining out",
            date=today - timedelta(days=10),
            created_by=admin.id
        ),
    ]

    for record in records:
        db.add(record)
    db.commit()

    print(f"Created {len(records)} financial records")

    # Summary
    print("\n" + "="*50)
    print("SEED DATA CREATED SUCCESSFULLY")
    print("="*50)
    print("\nTest Accounts:")
    print("-" * 50)
    print(f"{'Role':<12} {'Username':<15} {'Password':<15}")
    print("-" * 50)
    print(f"{'Admin':<12} {'admin':<15} {'admin123':<15}")
    print(f"{'Analyst':<12} {'analyst':<15} {'analyst123':<15}")
    print(f"{'Viewer':<12} {'viewer':<15} {'viewer123':<15}")
    print("-" * 50)
    print("\nStart the server with: uvicorn app.main:app --reload")
    print("API Docs available at: http://localhost:8000/docs")

except Exception as e:
    print(f"Error seeding database: {e}")
    db.rollback()
    raise
finally:
    db.close()
