"""
System Tests — Assessment Router (/assessment endpoints)
"""
import pytest


class TestGetQuestions:
    """Assessment savollari endpoint testlari"""

    def test_get_questions_returns_10(self, client):
        """/assessment/questions 10 ta savol qaytarishi"""
        resp = client.get("/assessment/questions")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 10
        assert len(data["questions"]) == 10

    def test_questions_have_required_fields(self, client):
        """Har bir savolda id, category, question, options bo'lishi"""
        resp = client.get("/assessment/questions")
        questions = resp.json()["questions"]
        for q in questions:
            assert "id" in q
            assert "category" in q
            assert "question" in q
            assert "options" in q
            assert len(q["options"]) == 4

    def test_questions_cover_all_categories(self, client):
        """KYC, AML, Mahsulotlar, Mijozlar_xizmati, Xavfsizlik kategoriyalari mavjud"""
        resp = client.get("/assessment/questions")
        categories = {q["category"] for q in resp.json()["questions"]}
        assert "KYC" in categories
        assert "AML" in categories
        assert "Mahsulotlar" in categories
        assert "Mijozlar_xizmati" in categories
        assert "Xavfsizlik" in categories


class TestSubmitAssessment:
    """Assessment topshirish testlari"""

    def test_submit_all_correct(self, client, employee_user, employee_headers):
        """Barcha to'g'ri javoblar — 10.0 overall_score"""
        answers = {
            "kyc_1": "B", "kyc_2": "B",
            "aml_1": "B", "aml_2": "C",
            "prod_1": "B", "prod_2": "B",
            "cs_1": "B", "cs_2": "B",
            "sec_1": "B", "sec_2": "B",
        }
        resp = client.post("/assessment/submit",
            json={"answers": answers},
            headers=employee_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["overall_score"] == 10.0
        assert data["kyc_score"] == 10.0

    def test_submit_all_wrong(self, client, employee_user, employee_headers):
        """Barcha noto'g'ri javoblar — 0.0 overall_score"""
        answers = {k: "D" for k in ["kyc_1","kyc_2","aml_1","aml_2","prod_1","prod_2","cs_1","cs_2","sec_1","sec_2"]}
        resp = client.post("/assessment/submit",
            json={"answers": answers},
            headers=employee_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["overall_score"] == 0.0

    def test_submit_creates_learning_path(self, client, employee_user, employee_headers):
        """Assessment topshirgandan so'ng learning_path hosil bo'lishi"""
        answers = {"kyc_1": "B", "kyc_2": "B", "aml_1": "B", "aml_2": "C",
                   "prod_1": "B", "prod_2": "B", "cs_1": "B", "cs_2": "B",
                   "sec_1": "B", "sec_2": "B"}
        resp = client.post("/assessment/submit", json={"answers": answers}, headers=employee_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data["learning_path"], list)
        assert len(data["learning_path"]) > 0

    def test_submit_without_auth_returns_401(self, client):
        """Token bo'lmasa 401 qaytarishi"""
        resp = client.post("/assessment/submit", json={"answers": {}})
        assert resp.status_code in (401, 403)
