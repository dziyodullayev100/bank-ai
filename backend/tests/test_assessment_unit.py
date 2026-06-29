"""
Unit Tests — Assessment Scoring Logic
HTTP so'rovi YO'Q, faqat scoring algoritmini testlash.
"""
import pytest


# Scoring logikasi (assessment_router.py dan ko'chirilgan sof funksiya)
CORRECT_ANSWERS = {
    "kyc_1": "B", "kyc_2": "B",
    "aml_1": "B", "aml_2": "C",
    "prod_1": "B", "prod_2": "B",
    "cs_1": "B", "cs_2": "B",
    "sec_1": "B", "sec_2": "B",
}

CATEGORY_MAP = {
    "kyc": ["kyc_1", "kyc_2"],
    "aml": ["aml_1", "aml_2"],
    "products": ["prod_1", "prod_2"],
    "customer_service": ["cs_1", "cs_2"],
    "security": ["sec_1", "sec_2"],
}


def calculate_scores(answers: dict) -> dict:
    """Assessment_router.py dagi scoring mantig'i (test uchun ajratilgan)"""
    scores = {}
    for cat, qids in CATEGORY_MAP.items():
        cat_correct = sum(1 for qid in qids if answers.get(qid, "").upper() == CORRECT_ANSWERS[qid])
        scores[cat] = (cat_correct / len(qids)) * 10
    scores["overall"] = sum(v for k, v in scores.items()) / len(CATEGORY_MAP)
    return scores


class TestAssessmentScoring:
    """Assessment ball hisoblash testlari"""

    def test_all_correct_gives_max_score(self):
        """Barcha to'g'ri javoblar — har kategoriyada 10/10"""
        answers = {
            "kyc_1": "B", "kyc_2": "B",
            "aml_1": "B", "aml_2": "C",
            "prod_1": "B", "prod_2": "B",
            "cs_1": "B", "cs_2": "B",
            "sec_1": "B", "sec_2": "B",
        }
        scores = calculate_scores(answers)
        assert scores["kyc"] == 10.0
        assert scores["aml"] == 10.0
        assert scores["products"] == 10.0
        assert scores["customer_service"] == 10.0
        assert scores["security"] == 10.0
        assert scores["overall"] == 10.0

    def test_all_wrong_gives_zero_score(self):
        """Barcha noto'g'ri javoblar — 0/10"""
        answers = {k: "D" for k in CORRECT_ANSWERS}
        scores = calculate_scores(answers)
        assert scores["kyc"] == 0.0
        assert scores["aml"] == 0.0
        assert scores["overall"] == 0.0

    def test_half_correct_gives_five(self):
        """Yarim to'g'ri javoblar — 5/10"""
        answers = {
            "kyc_1": "B", "kyc_2": "D",   # KYC: 1/2
            "aml_1": "B", "aml_2": "D",   # AML: 1/2
            "prod_1": "B", "prod_2": "D",  # Prod: 1/2
            "cs_1": "B",  "cs_2": "D",    # CS: 1/2
            "sec_1": "B", "sec_2": "D",   # Sec: 1/2
        }
        scores = calculate_scores(answers)
        assert scores["kyc"] == 5.0
        assert scores["overall"] == 5.0

    def test_overall_is_average_of_categories(self):
        """overall = kategoriyalar o'rtachasi"""
        answers = {
            "kyc_1": "B", "kyc_2": "B",   # KYC: 10
            "aml_1": "D", "aml_2": "D",   # AML: 0
            "prod_1": "D", "prod_2": "D", # Products: 0
            "cs_1": "D",  "cs_2": "D",   # CS: 0
            "sec_1": "D", "sec_2": "D",  # Security: 0
        }
        scores = calculate_scores(answers)
        expected_overall = (10 + 0 + 0 + 0 + 0) / 5
        assert scores["overall"] == expected_overall

    def test_empty_answers_gives_zero(self):
        """Bo'sh javoblar — 0 ball"""
        scores = calculate_scores({})
        assert scores["kyc"] == 0.0
        assert scores["overall"] == 0.0

    def test_scores_are_in_valid_range(self):
        """Barcha balllar 0-10 oralig'ida bo'lishi kerak"""
        answers = {"kyc_1": "B", "aml_2": "C"}  # qisman javoblar
        scores = calculate_scores(answers)
        for key, val in scores.items():
            assert 0.0 <= val <= 10.0, f"{key} = {val} diapazonda emas!"
