"""
System Tests — Admin Router (/auth/admin/* endpoints)
"""
import pytest


class TestAdminCreateUser:
    """Admin yangi xodim yaratish testlari"""

    def test_admin_can_create_user(self, client, admin_user, admin_headers):
        """Admin yangi employee yarata oladi — 201"""
        resp = client.post("/auth/admin/create-user",
            json={"employee_id": "NEW_EMP01", "full_name": "Yangi Xodim", "role": "employee"},
            cookies={"access_token": admin_headers["Cookie"].split("=", 1)[1]}
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["employee_id"] == "NEW_EMP01"
        assert data["full_name"] == "Yangi Xodim"
        assert "temporary_password" in data
        assert data["must_change_password"] is True

    def test_admin_create_duplicate_user_fails(self, client, admin_user, admin_headers, employee_user):
        """Mavjud employee_id bilan user yaratish — 400"""
        resp = client.post("/auth/admin/create-user",
            json={"employee_id": "test_emp", "full_name": "Dublikat", "role": "employee"},
            cookies={"access_token": admin_headers["Cookie"].split("=", 1)[1]}
        )
        assert resp.status_code == 400

    def test_employee_cannot_create_user(self, client, employee_user, employee_token):
        """Employee admin endpoint ga kira olmaydi — 403"""
        resp = client.post("/auth/admin/create-user",
            json={"employee_id": "NEW_EMP02", "full_name": "Test", "role": "employee"},
            cookies={"access_token": employee_token}
        )
        assert resp.status_code == 403

    def test_create_admin_role_user(self, client, admin_user, admin_headers):
        """Admin boshqa admin user yarata oladi"""
        resp = client.post("/auth/admin/create-user",
            json={"employee_id": "ADMIN02", "full_name": "Ikkinchi Admin", "role": "admin"},
            cookies={"access_token": admin_headers["Cookie"].split("=", 1)[1]}
        )
        assert resp.status_code == 201
        assert resp.json()["employee_id"] == "ADMIN02"


class TestAdminToggleStatus:
    """Foydalanuvchi holatini o'zgartirish testlari"""

    def test_admin_can_block_user(self, client, admin_user, admin_headers, employee_user):
        """Admin employee'ni bloklaya oladi"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post(f"/auth/admin/toggle-status/{employee_user.id}", cookies={"access_token": token})
        assert resp.status_code == 200
        assert resp.json()["is_active"] is False

    def test_admin_can_unblock_user(self, client, admin_user, admin_headers, db, employee_user):
        """Admin bloklangan employee'ni faollashtira oladi"""
        employee_user.is_active = False
        db.commit()
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post(f"/auth/admin/toggle-status/{employee_user.id}", cookies={"access_token": token})
        assert resp.status_code == 200
        assert resp.json()["is_active"] is True

    def test_admin_cannot_block_himself(self, client, admin_user, admin_headers):
        """Admin o'zini bloklay olmaydi — 400"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post(f"/auth/admin/toggle-status/{admin_user.id}", cookies={"access_token": token})
        assert resp.status_code == 400

    def test_toggle_nonexistent_user_404(self, client, admin_user, admin_headers):
        """Mavjud bo'lmagan user ID — 404"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post("/auth/admin/toggle-status/99999", cookies={"access_token": token})
        assert resp.status_code == 404


class TestAdminResetPassword:
    """Parol reset testlari"""

    def test_admin_reset_password(self, client, admin_user, admin_headers, employee_user):
        """Admin employee parolini reset qila oladi"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post(f"/auth/admin/reset-password/{employee_user.id}",
            json={"new_temporary_password": "TempPass123!"},
            cookies={"access_token": token}
        )
        assert resp.status_code == 200
        assert resp.json()["must_change_password"] is True

    def test_reset_short_password_fails(self, client, admin_user, admin_headers, employee_user):
        """Juda qisqa parol — 400"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.post(f"/auth/admin/reset-password/{employee_user.id}",
            json={"new_temporary_password": "ab"},
            cookies={"access_token": token}
        )
        assert resp.status_code == 400


class TestAdminListUsers:
    """Foydalanuvchilar ro'yxati testlari"""

    def test_admin_list_users(self, client, admin_user, admin_headers):
        """Admin barcha foydalanuvchilar ro'yxatini ko'ra oladi"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.get("/auth/admin/users", cookies={"access_token": token})
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_employee_cannot_list_users(self, client, employee_user, employee_token):
        """Employee foydalanuvchilar ro'yxatini ko'ra olmaydi — 403"""
        resp = client.get("/auth/admin/users", cookies={"access_token": employee_token})
        assert resp.status_code == 403


class TestAuditLogs:
    """Audit jurnal testlari"""

    def test_admin_can_view_audit_logs(self, client, admin_user, admin_headers):
        """Admin audit loglarni ko'ra oladi"""
        token = admin_headers["Cookie"].split("=", 1)[1]
        resp = client.get("/auth/admin/audit-logs", cookies={"access_token": token})
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
