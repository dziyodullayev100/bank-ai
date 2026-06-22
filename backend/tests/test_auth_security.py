import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, get_db, engine, init_db
from models import User, Base
from auth import get_password_hash, create_access_token, verify_password, pwd_context
from passlib.context import CryptContext

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Test uchun alohida SQLite bazasi (in-memory)
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency override
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(scope="function") # Har bir test uchun yangi baza
def db():
    # Testlardan oldin jadvallarni yaratish
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # In-memory bazada metadata o'chirish kerakmi?
        Base.metadata.drop_all(bind=engine)

def test_blocked_user_session_rejection(db):
    """Bloklangan foydalanuvchi amal qiluvchi token bilan amali rad etilishi kerak."""
    # 1. Foydalanuvchi yaratish (faol)
    user = User(
        employee_id="SESS_TEST", 
        full_name="Session Test", 
        hashed_password=get_password_hash("pass123"),
        is_active=True
    )
    db.add(user)
    db.commit()
    
    # 2. Token olish
    token = create_access_token({"sub": user.employee_id})
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Foydalanuvchini bloklash (DB darajasida)
    user.is_active = False
    db.commit()
    
    # 4. Amallarga urinish -> 403 qaytishi kerak
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 403
    assert "bloklangan" in response.json()["detail"].lower()
    
    # Tozalash
    db.delete(user)
    db.commit()

def test_password_hash_upgrade(db):
    """sha256_crypt hashi login paytida pbkdf2_sha256'ga upgrade bo'lishi kerak."""
    # 1. Eski sha256_crypt bilan foydalanuvchi yaratish
    from passlib.hash import sha256_crypt
    old_hash = sha256_crypt.hash("secure_pass")
    
    user = User(
        employee_id="HASH_UPGRADE", 
        full_name="Hash Upgrade Test", 
        hashed_password=old_hash,
        is_active=True
    )
    db.add(user)
    db.commit()
    
    # 2. Login qilish
    response = client.post("/auth/login", data={"username": "HASH_UPGRADE", "password": "secure_pass"})
    assert response.status_code == 200
    
    # 3. Bazadagi hashni tekshirish (pbkdf2_sha256 bo'lishi kerak)
    db.refresh(user)
    new_hash = user.hashed_password
    assert "$pbkdf2-sha256$" in new_hash
    assert pwd_context.verify("secure_pass", new_hash) == True
    
    # Tozalash
    db.delete(user)
    db.commit()
