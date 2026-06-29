"""
System Tests — Progress Router (/progress endpoints)
"""
import pytest
from models import Progress, Module


class TestDashboard:
    """Dashboard statistika testlari"""

    def test_dashboard_returns_stats(self, client, employee_user, employee_headers):
        """/progress/dashboard statistika qaytarishi"""
        resp = client.get("/progress/dashboard", headers=employee_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "total_modules" in data
        assert "completed_modules" in data
        assert "overall_progress_percentage" in data

    def test_dashboard_empty_user_zero_completed(self, client, employee_user, employee_headers):
        """Yangi foydalanuvchi dashboard — 0 completed"""
        resp = client.get("/progress/dashboard", headers=employee_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["completed_modules"] == 0
        assert data["overall_progress_percentage"] == 0.0


class TestModulesProgress:
    """Modullar ro'yxati testlari"""

    def test_modules_list_returns_all_modules(self, client, employee_user, employee_headers):
        """/progress/modules barcha modullarni qaytarishi"""
        resp = client.get("/progress/modules", headers=employee_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "modules" in data
        assert len(data["modules"]) == 5  # 5 ta demo modul

    def test_modules_have_required_fields(self, client, employee_user, employee_headers):
        """Har bir modulda module_id, status, completion_percentage bo'lishi"""
        resp = client.get("/progress/modules", headers=employee_headers)
        modules = resp.json()["modules"]
        for m in modules:
            assert "module_id" in m
            assert "status" in m
            assert "completion_percentage" in m


class TestCompleteModule:
    """Modulni yakunlash testlari"""

    def test_complete_unlocked_module(self, client, db, employee_user, employee_headers):
        """Qulfdan chiqarilgan modulni yakunlash — 200"""
        module = db.query(Module).filter(Module.order_index == 1).first()
        prog = Progress(user_id=employee_user.id, module_id=module.id, status="unlocked")
        db.add(prog)
        db.commit()

        resp = client.post(f"/progress/module/{module.id}/complete", headers=employee_headers)
        assert resp.status_code == 200
        assert "yakunlandi" in resp.json()["message"].lower()

    def test_complete_locked_module_forbidden(self, client, db, employee_user, employee_headers):
        """Qulflangan modulni yakunlash — 403"""
        module = db.query(Module).filter(Module.order_index == 2).first()
        prog = Progress(user_id=employee_user.id, module_id=module.id, status="locked")
        db.add(prog)
        db.commit()

        resp = client.post(f"/progress/module/{module.id}/complete", headers=employee_headers)
        assert resp.status_code == 403

    def test_complete_nonexistent_progress_404(self, client, employee_user, employee_headers):
        """Progress mavjud bo'lmagan modul — 404"""
        resp = client.post("/progress/module/9999/complete", headers=employee_headers)
        assert resp.status_code == 404

    def test_complete_module_unlocks_next(self, client, db, employee_user, employee_headers):
        """Birinchi modulni yakunlash ikkinchisini ochishi"""
        # Birinchi ikki modul uchun progress yaratish
        m1 = db.query(Module).filter(Module.order_index == 1).first()
        m2 = db.query(Module).filter(Module.order_index == 2).first()
        db.add(Progress(user_id=employee_user.id, module_id=m1.id, status="unlocked"))
        db.add(Progress(user_id=employee_user.id, module_id=m2.id, status="locked"))
        db.commit()

        resp = client.post(f"/progress/module/{m1.id}/complete", headers=employee_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data.get("next_module_unlocked") == m2.id
