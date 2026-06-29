"""
Unit Tests — Auth (auth.py)
Izolyatsiyalangan holda autentifikatsiya funksiyalarini testlash.
"""
import pytest
from datetime import timedelta
from jose import jwt, JWTError

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth import (
    get_password_hash, verify_password,
    create_access_token, SECRET_KEY, ALGORITHM
)


class TestPasswordHashing:
    """Parol xeshlash va tekshirish testlari"""

    def test_hash_returns_string(self):
        """Hash string qaytarishi kerak"""
        result = get_password_hash("testpassword")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_hash_is_not_plaintext(self):
        """Hash ochiq matnga teng bo'lmasligi kerak"""
        password = "MySecret123!"
        hashed = get_password_hash(password)
        assert hashed != password

    def test_verify_correct_password(self):
        """To'g'ri parol verify True qaytarishi kerak"""
        password = "CorrectPass99!"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        """Noto'g'ri parol verify False qaytarishi kerak"""
        hashed = get_password_hash("CorrectPass99!")
        assert verify_password("WrongPass000!", hashed) is False

    def test_verify_empty_password(self):
        """Bo'sh parol noto'g'ri parolga teng bo'lmasligi kerak"""
        hashed = get_password_hash("SomePass123!")
        assert verify_password("", hashed) is False

    def test_same_password_different_hashes(self):
        """Bir xil parolning xeshlari har xil bo'lishi kerak (salt tufayli)"""
        password = "SamePass123!"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        assert hash1 != hash2
        # Lekin ikkalasi ham verify qilishi kerak
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTToken:
    """JWT token yaratish va decode qilish testlari"""

    def test_create_token_returns_string(self):
        """Token string bo'lishi kerak"""
        token = create_access_token({"sub": "emp123"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_contains_subject(self):
        """Token decode qilinganda sub maydoni bo'lishi kerak"""
        token = create_access_token({"sub": "emp123", "role": "admin"})
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "emp123"
        assert payload["role"] == "admin"

    def test_token_contains_expiry(self):
        """Token muddati (exp) bo'lishi kerak"""
        token = create_access_token({"sub": "emp123"})
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert "exp" in payload

    def test_custom_expiry(self):
        """Maxsus muddatli token yaratish"""
        import time
        delta = timedelta(seconds=5)
        token = create_access_token({"sub": "emp123"}, expires_delta=delta)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "emp123"

    def test_invalid_token_raises_exception(self):
        """Noto'g'ri token JWTError chiqarishi kerak"""
        with pytest.raises(JWTError):
            jwt.decode("invalid.token.here", SECRET_KEY, algorithms=[ALGORITHM])

    def test_wrong_secret_raises_exception(self):
        """Noto'g'ri secret bilan decode JWTError chiqarishi kerak"""
        token = create_access_token({"sub": "emp123"})
        with pytest.raises(JWTError):
            jwt.decode(token, "wrong-secret", algorithms=[ALGORITHM])
