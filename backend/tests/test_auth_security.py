"""
System Tests — Auth Security (test_auth_security.py)
Bloklangan foydalanuvchi va hash upgrade testlari.
"""
import pytest
from auth import get_password_hash, create_access_token, pwd_context
from models import User


class TestBlockedUserRejection:
    """Bloklangan foydalanuvchi testlari"""

    def test_blocked_user_session_rejection(self, client, db):
        """Bloklangan foydalanuvchi amal qiluvchi token bilan amali rad etilishi kerak."""
        user = User(
            employee_id="SESS_TEST",
            full_name="Session Test",
            hashed_password=get_password_hash("pass123"),
            is_active=True
        )
        db.add(user)
        db.commit()

        token = create_access_token({"sub": user.employee_id})
        headers = {"Authorization": f"Bearer {token}"}

        # Foydalanuvchini bloklash
        user.is_active = False
        db.commit()

        # Amalga urinish -> 403 qaytishi kerak
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 403
        assert "bloklangan" in response.json()["detail"].lower()


class TestPasswordHashUpgrade:
    """Parol hash upgrade testlari"""

    def test_password_hash_upgrade(self, client, db):
        """sha256_crypt hashi login paytida pbkdf2_sha256 ga upgrade bo'lishi kerak."""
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

        response = client.post("/auth/login", data={"username": "HASH_UPGRADE", "password": "secure_pass"})
        assert response.status_code == 200

        db.refresh(user)
        new_hash = user.hashed_password
        assert "$pbkdf2-sha256$" in new_hash
        assert pwd_context.verify("secure_pass", new_hash) is True
