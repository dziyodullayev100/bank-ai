"""
Unit Tests — Quiz Scoring Logic
HTTP so'rovi YO'Q, faqat quiz ball va pass/fail mantiqini testlash.
"""
import pytest


def calculate_quiz_result(correct_count: int, total_questions: int) -> dict:
    """Quiz submit endpointidagi scoring mantig'i (test uchun ajratilgan)"""
    if total_questions == 0:
        return {"score": 0.0, "passed": False}
    score = (correct_count / total_questions) * 100
    passed = score >= 70
    return {"score": score, "passed": passed, "correct_count": correct_count, "total_questions": total_questions}


class TestQuizScoring:
    """Quiz ball hisoblash va pass/fail chegarasi testlari"""

    def test_perfect_score(self):
        """10/10 to'g'ri — 100% va passed=True"""
        result = calculate_quiz_result(10, 10)
        assert result["score"] == 100.0
        assert result["passed"] is True

    def test_passing_threshold_70_percent(self):
        """7/10 = 70% — aynan chegara, passed=True"""
        result = calculate_quiz_result(7, 10)
        assert result["score"] == 70.0
        assert result["passed"] is True

    def test_just_below_threshold(self):
        """6/10 = 60% — chegaradan past, passed=False"""
        result = calculate_quiz_result(6, 10)
        assert result["score"] == 60.0
        assert result["passed"] is False

    def test_zero_correct(self):
        """0 to'g'ri — 0% va passed=False"""
        result = calculate_quiz_result(0, 10)
        assert result["score"] == 0.0
        assert result["passed"] is False

    def test_score_formula(self):
        """Ball formulasi: (to'g'ri / jami) * 100"""
        result = calculate_quiz_result(3, 10)
        assert result["score"] == 30.0

    def test_single_question_pass(self):
        """1 ta savoldan 1 ta to'g'ri — 100%"""
        result = calculate_quiz_result(1, 1)
        assert result["score"] == 100.0
        assert result["passed"] is True

    def test_single_question_fail(self):
        """1 ta savoldan 0 ta to'g'ri — 0%"""
        result = calculate_quiz_result(0, 1)
        assert result["score"] == 0.0
        assert result["passed"] is False

    def test_score_is_float(self):
        """Ball float bo'lishi kerak"""
        result = calculate_quiz_result(5, 10)
        assert isinstance(result["score"], float)

    def test_counts_preserved(self):
        """correct_count va total_questions saqlanishi kerak"""
        result = calculate_quiz_result(8, 10)
        assert result["correct_count"] == 8
        assert result["total_questions"] == 10
