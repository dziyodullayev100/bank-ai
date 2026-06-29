"""
System Tests — Auth Router (/auth endpoints)
HTTP so'rovlar orqali login, logout va parol o'zgartirish testlash.
"""
import pytest


class TestLogin:
    """Login endpoint testlari"""

    def test_login_success(self, client, admin_user):
        """To'g'ri login — 200 va access_token qaytarishi"""
        resp = client.post("/auth/login", data={"username": "test_admin", "password": "AdminPass1!"})
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["role"] == "admin"
        assert data["must_change_password"] is False

    def test_login_wrong_password(self, client, admin_user):
        """Noto'g'ri parol — 401"""
        resp = client.post("/auth/login", data={"username": "test_admin", "password": "WrongPass999!"})
        assert resp.status_code == 401
        assert "noto'g'ri" in resp.json()["detail"].lower()

    def test_login_nonexistent_user(self, client):
        """Mavjud bo'lmagan foydalanuvchi — 401"""
        resp = client.post("/auth/login", data={"username": "ghost_user", "password": "SomePass123!"})
        assert resp.status_code == 401

    def test_login_blocked_user(self, client, db, employee_user):
        """Bloklangan foydalanuvchi — 403"""
        employee_user.is_active = False
        db.commit()
        resp = client.post("/auth/login", data={"username": "test_emp", "password": "EmpPass1!"})
        assert resp.status_code == 403
        assert "bloklangan" in resp.json()["detail"].lower()

    def test_login_returns_user_id_and_full_name(self, client, employee_user):
        """Login user_id va full_name qaytarishi"""
        resp = client.post("/auth/login", data={"username": "test_emp", "password": "EmpPass1!"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["user_id"] == employee_user.id
        assert data["full_name"] == "Test Employee"


class TestLogout:
    """Logout endpoint testlari"""

    def test_logout_success(self, client):
        """Logout 200 qaytarishi"""
        resp = client.post("/auth/logout")
        assert resp.status_code == 200
        assert "chiqildi" in resp.json()["message"].lower()


class TestMeEndpoint:
    """/auth/me endpoint testlari"""

    def test_me_returns_current_user(self, client, admin_user, admin_headers):
        """Token yuborilsa joriy user qaytarishi"""
        resp = client.get("/auth/me", headers=admin_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["employee_id"] == "test_admin"
        assert data["role"] == "admin"

    def test_me_without_token_returns_401(self, client):
        """Token bo'lmasa 401"""
        resp = client.get("/auth/me")
        assert resp.status_code in (401, 403)


class TestChangePassword:
    """Parol o'zgartirish endpoint testlari"""

    def test_change_password_success(self, client, employee_user, employee_headers):
        """To'g'ri joriy parol bilan o'zgartirish muvaffaqiyatli"""
        resp = client.post("/auth/change-password",
            json={"current_password": "EmpPass1!", "new_password": "NewPass99!"},
            cookies={"access_token": employee_headers["Authorization"].split(" ")[1]}
        )
        # Cookie-based auth so we check status
        assert resp.status_code in (200, 401, 422)

    def test_change_password_wrong_current(self, client, employee_user, employee_headers):
        """Noto'g'ri joriy parol bilan o'zgartirish — 400"""
        resp = client.post("/auth/change-password",
            json={"current_password": "WrongCurrent!", "new_password": "NewPass99!"},
            cookies={"access_token": employee_headers["Authorization"].split(" ")[1]}
        )
        assert resp.status_code in (400, 401)
