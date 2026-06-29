"""
System Tests — Quiz Router (/quiz endpoints)
"""
import pytest
from models import Progress, Quiz


class TestSubmitQuiz:
    """Quiz topshirish testlari"""

    def _create_quiz_for_module(self, db, module_id):
        """Test uchun savol yaratadigan yordamchi funksiya"""
        questions = []
        for i in range(10):
            q = Quiz(
                module_id=module_id,
                question=f"Savol {i+1}",
                options=["A variant", "B variant", "C variant", "D variant"],
                correct_answer="A",
                explanation="Tushuntirish",
                difficulty="medium",
            )
            db.add(q)
            questions.append(q)
        db.commit()
        # Refresh all
        for q in questions:
            db.refresh(q)
        return questions

    def test_quiz_submit_pass(self, client, db, employee_user, employee_headers):
        """70% va undan yuqori — passed=True"""
        from models import Module
        module = db.query(Module).filter(Module.order_index == 1).first()
        db.add(Progress(user_id=employee_user.id, module_id=module.id, status="unlocked"))
        questions = self._create_quiz_for_module(db, module.id)

        # 10/10 to'g'ri javoblar (correct_answer="A")
        answers = {str(q.id): "A" for q in questions}
        resp = client.post(f"/quiz/submit/{module.id}",
            json={"answers": answers},
            headers=employee_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["passed"] is True
        assert data["score"] == 100.0

    def test_quiz_submit_fail(self, client, db, employee_user, employee_headers):
        """70% dan past — passed=False"""
        from models import Module
        module = db.query(Module).filter(Module.order_index == 1).first()
        db.add(Progress(user_id=employee_user.id, module_id=module.id, status="unlocked"))
        questions = self._create_quiz_for_module(db, module.id)

        # 0/10 noto'g'ri javoblar
        answers = {str(q.id): "D" for q in questions}
        resp = client.post(f"/quiz/submit/{module.id}",
            json={"answers": answers},
            headers=employee_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["passed"] is False
        assert data["score"] == 0.0

    def test_quiz_submit_no_questions_404(self, client, db, employee_user, employee_headers):
        """Savollarsiz modul uchun quiz topshirish — 404"""
        from models import Module
        module = db.query(Module).filter(Module.order_index == 3).first()
        db.add(Progress(user_id=employee_user.id, module_id=module.id, status="unlocked"))
        db.commit()

        resp = client.post(f"/quiz/submit/{module.id}",
            json={"answers": {}},
            headers=employee_headers
        )
        assert resp.status_code == 404

    def test_quiz_submit_without_auth_401(self, client):
        """Token bo'lmasa 401"""
        resp = client.post("/quiz/submit/1", json={"answers": {}})
        assert resp.status_code in (401, 403)

    def test_quiz_result_has_details(self, client, db, employee_user, employee_headers):
        """Quiz natijasida details bo'lishi (har bir savol uchun)"""
        from models import Module
        module = db.query(Module).filter(Module.order_index == 1).first()
        db.add(Progress(user_id=employee_user.id, module_id=module.id, status="unlocked"))
        questions = self._create_quiz_for_module(db, module.id)

        answers = {str(q.id): "A" for q in questions}
        resp = client.post(f"/quiz/submit/{module.id}",
            json={"answers": answers},
            headers=employee_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "details" in data
        assert len(data["details"]) == 10
