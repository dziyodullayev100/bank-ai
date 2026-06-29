"""
Integration Tests — Full User Lifecycle Flows
Bir nechta endpoint ketma-ket ishlatilishini testlash.
"""
import pytest
from models import Progress, Module


class TestAdminUserLifecycle:
    """Admin — User yaratish, bloklash, aktivlashtirish sikli"""

    def test_create_block_unblock_flow(self, client, admin_user, admin_headers):
        """
        TO'LIQ SIKLPRO:
        1. Admin yangi user yaratadi
        2. User login qiladi
        3. Admin user'ni bloklaydi
        4. Bloklangan user login qila olmaydi
        5. Admin user'ni aktivlashtiradi
        6. User yana login qila oladi
        """
        # 1. Admin yangi user yaratadi
        create_resp = client.post("/auth/admin/create-user",
            json={"employee_id": "LIFECYCLE_EMP", "full_name": "Lifecycle Test", "role": "employee"},
            headers=admin_headers
        )
        assert create_resp.status_code == 201
        temp_pass = create_resp.json()["temporary_password"]

        # 2. User login qiladi
        login_resp = client.post("/auth/login",
            data={"username": "LIFECYCLE_EMP", "password": temp_pass}
        )
        assert login_resp.status_code == 200
        assert login_resp.json()["must_change_password"] is True
        user_id = login_resp.json()["user_id"]

        # 3. Admin user'ni bloklaydi
        block_resp = client.post(f"/auth/admin/toggle-status/{user_id}", headers=admin_headers)
        assert block_resp.status_code == 200
        assert block_resp.json()["is_active"] is False

        # 4. Bloklangan user login qila olmaydi
        blocked_login = client.post("/auth/login",
            data={"username": "LIFECYCLE_EMP", "password": temp_pass}
        )
        assert blocked_login.status_code == 403

        # 5. Admin user'ni aktivlashtiradi
        unblock_resp = client.post(f"/auth/admin/toggle-status/{user_id}", headers=admin_headers)
        assert unblock_resp.status_code == 200
        assert unblock_resp.json()["is_active"] is True

        # 6. User yana login qila oladi
        relogin_resp = client.post("/auth/login",
            data={"username": "LIFECYCLE_EMP", "password": temp_pass}
        )
        assert relogin_resp.status_code == 200


class TestFullEmployeeOnboardingFlow:
    """Xodim — to'liq onboarding jarayoni sikli"""

    def test_assessment_to_completion_flow(self, client, db, admin_user, admin_headers):
        """
        TO'LIQ SIKL:
        1. Admin yangi employee yaratadi
        2. Employee login qiladi
        3. Employee assessment topshiradi (learning path hosil bo'ladi)
        4. Employee birinchi qulflangan modulni ko'radi
        5. Employee modulni yakunlaydi
        6. Dashboard yangilangan ko'rsatkichlari tekshiriladi
        """
        # 1. Admin yangi employee yaratadi
        create_resp = client.post("/auth/admin/create-user",
            json={"employee_id": "ONBOARD_EMP", "full_name": "Onboarding Test", "role": "employee"},
            headers=admin_headers
        )
        assert create_resp.status_code == 201
        temp_pass = create_resp.json()["temporary_password"]
        user_id = create_resp.json()["id"]

        # 2. Employee login qiladi
        login_resp = client.post("/auth/login",
            data={"username": "ONBOARD_EMP", "password": temp_pass}
        )
        assert login_resp.status_code == 200
        emp_token = login_resp.json()["access_token"]
        emp_headers = {"Authorization": f"Bearer {emp_token}"}

        # 3. Employee assessment topshiradi (barcha to'g'ri)
        answers = {
            "kyc_1": "B", "kyc_2": "B", "aml_1": "B", "aml_2": "C",
            "prod_1": "B", "prod_2": "B", "cs_1": "B", "cs_2": "B",
            "sec_1": "B", "sec_2": "B",
        }
        assess_resp = client.post("/assessment/submit",
            json={"answers": answers}, headers=emp_headers
        )
        assert assess_resp.status_code == 200
        learning_path = assess_resp.json()["learning_path"]
        assert len(learning_path) > 0

        # 4. Employee modellar ro'yxatini ko'radi
        modules_resp = client.get("/progress/modules", headers=emp_headers)
        assert modules_resp.status_code == 200

        # 5. Birinchi modulni yakunlaydi
        first_module_id = learning_path[0]
        complete_resp = client.post(f"/progress/module/{first_module_id}/complete",
            headers=emp_headers
        )
        assert complete_resp.status_code == 200

        # 6. Dashboard ko'rsatkichlari yangilandi
        dashboard_resp = client.get("/progress/dashboard", headers=emp_headers)
        assert dashboard_resp.status_code == 200
        dashboard = dashboard_resp.json()
        assert dashboard["completed_modules"] >= 1
        assert dashboard["overall_progress_percentage"] > 0


class TestAssessmentRepeatability:
    """Assessment qayta topshirish testlari"""

    def test_can_resubmit_assessment(self, client, employee_user, employee_headers):
        """Employee assessment'ni qayta topshira oladi (yangilaydi)"""
        answers = {"kyc_1": "B", "kyc_2": "B", "aml_1": "B", "aml_2": "C",
                   "prod_1": "B", "prod_2": "B", "cs_1": "B", "cs_2": "B",
                   "sec_1": "B", "sec_2": "B"}
        
        # Birinchi marta
        r1 = client.post("/assessment/submit", json={"answers": answers}, headers=employee_headers)
        assert r1.status_code == 200

        # Ikkinchi marta (yangilash)
        r2 = client.post("/assessment/submit", json={"answers": answers}, headers=employee_headers)
        assert r2.status_code == 200
