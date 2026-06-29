"""
Shared test fixtures for Bank AI test suite.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from database import get_db
from models import Base, User, Module
from auth import get_password_hash, create_access_token

# ── Test database setup ─────────────────────────────────────────────────────
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# ── Session-scoped: create tables ONCE for the whole test run ────────────────

@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Tables are created ONCE and never dropped during the test session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ── Module seed: run once per session ────────────────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def seed_modules(create_tables):
    """Demo modullarni bir marta qo'shish."""
    db = TestingSessionLocal()
    if db.query(Module).count() == 0:
        modules = [
            Module(title="KYC Fundamentals", title_uz="KYC Asoslari", category="KYC", order_index=1, duration_minutes=30, content="KYC content", is_active=True),
            Module(title="AML Compliance", title_uz="AML Muvofiqligi", category="AML", order_index=2, duration_minutes=30, content="AML content", is_active=True),
            Module(title="Bank Products", title_uz="Bank Mahsulotlari", category="Mahsulotlar", order_index=3, duration_minutes=30, content="Products content", is_active=True),
            Module(title="Customer Service", title_uz="Mijozlar Xizmati", category="Mijozlar_xizmati", order_index=4, duration_minutes=30, content="CS content", is_active=True),
            Module(title="Cybersecurity", title_uz="Kiberxavfsizlik", category="Xavfsizlik", order_index=5, duration_minutes=30, content="Security content", is_active=True),
        ]
        for m in modules:
            db.add(m)
        db.commit()
    db.close()


# ── Function-scoped: clean up only non-module data between tests ──────────────

@pytest.fixture(autouse=True)
def clean_user_data():
    """Her test uchun foydalanuvchi va bog'liq ma'lumotlarni tozalash (modullarni saqlab)."""
    yield
    db = TestingSessionLocal()
    try:
        # Import all dependent models
        from models import (
            User, Assessment, Progress, Quiz, QuizAttempt,
            ChatSession, ChatMessage, AuditLog
        )
        db.query(ChatMessage).delete()
        db.query(ChatSession).delete()
        db.query(QuizAttempt).delete()
        db.query(Quiz).delete()
        db.query(Progress).delete()
        db.query(Assessment).delete()
        db.query(AuditLog).delete()
        db.query(User).delete()
        db.commit()
    finally:
        db.close()


# ── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def admin_user(db):
    """Test admin foydalanuvchisi."""
    user = User(
        employee_id="test_admin",
        full_name="Test Admin",
        role="admin",
        is_active=True,
        must_change_password=False,
        hashed_password=get_password_hash("AdminPass1!"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def employee_user(db):
    """Test xodim foydalanuvchisi."""
    user = User(
        employee_id="test_emp",
        full_name="Test Employee",
        role="employee",
        is_active=True,
        must_change_password=False,
        hashed_password=get_password_hash("EmpPass1!"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def admin_token(admin_user):
    return create_access_token({"sub": admin_user.employee_id, "user_id": admin_user.id, "role": "admin"})


@pytest.fixture
def employee_token(employee_user):
    return create_access_token({"sub": employee_user.employee_id, "user_id": employee_user.id, "role": "employee"})


@pytest.fixture
def admin_headers(admin_token):
    """Admin uchun Cookie-based auth (get_current_user ishlatuvchi endpointlar uchun)"""
    return {"Cookie": f"access_token={admin_token}"}


@pytest.fixture
def employee_headers(employee_token):
    """Employee uchun Bearer token auth"""
    return {"Authorization": f"Bearer {employee_token}"}


@pytest.fixture
def admin_cookie_headers(admin_token):
    """Admin uchun Cookie-based auth (admin endpoints)"""
    return {"Cookie": f"access_token={admin_token}"}


@pytest.fixture
def employee_bearer_headers(employee_token):
    """Employee uchun Bearer auth (assessment/progress/quiz/chat)"""
    return {"Authorization": f"Bearer {employee_token}"}


@pytest.fixture
def admin_bearer_headers(admin_token):
    """Admin uchun Bearer auth (assessment/progress/quiz/chat)"""
    return {"Authorization": f"Bearer {admin_token}"}
