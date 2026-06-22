from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx
import os

from database import get_db
from models import User, Assessment, Progress, Module
from auth import oauth2_scheme, get_current_user
from schemas import AssessmentResult

router = APIRouter(prefix="/assessment", tags=["Assessment"])

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8001")


@router.get("/questions")
def get_assessment_questions():
    """5 ta sohada 2 tadan savol - jami 10 ta savol"""
    questions = [
        # KYC
        {"id": "kyc_1", "category": "KYC", "question": "KYC (Know Your Customer) nima maqsadda amalga oshiriladi?", "options": ["Mijozlar sonini ko'paytirish", "Mijoz shaxsini tasdiqlash va xavfni baholash", "Bank xizmatlarini reklama qilish", "Foiz stavkasini hisoblash"]},
        {"id": "kyc_2", "category": "KYC", "question": "Yangi mijoz uchun KYC jarayonida qaysi hujjat talab qilinadi?", "options": ["Faqat telefon raqam", "Pasport yoki davlat ID", "Ijtimoiy tarmoq profili", "Elektron pochta manzili"]},
        # AML
        {"id": "aml_1", "category": "AML", "question": "AML (Anti-Money Laundering) qonunchiligiga ko'ra shubhali operatsiya nima?", "options": ["Oyda bir marta amalga oshirilgan operatsiya", "Tushunarsiz manbadan kelgan katta miqdordagi pul", "Mablag'ni omonat hisobiga o'tkazish", "Kredit karta to'lovi"],},
        {"id": "aml_2", "category": "AML", "question": "Qachon STR (Suspicious Transaction Report) yozilishi kerak?", "options": ["Har qanday operatsiyada", "Faqat 1 million so'mdan ortiq operatsiyalarda", "Shubhali yoki g'ayrioddiy faoliyat aniqlanganda", "Faqat xorijiy valyutada"],},
        # Mahsulotlar
        {"id": "prod_1", "category": "Mahsulotlar", "question": "Bank omonat hisobining asosiy afzalligi nima?", "options": ["Har kuni pull olish imkoniyati", "Pul saqlanadi va foiz daromad olinadi", "Kredit olish imkoniyati", "Valyuta almashinuvi"],},
        {"id": "prod_2", "category": "Mahsulotlar", "question": "Kredit kartaning debit kartadan asosiy farqi nima?", "options": ["Kredit kartada limit yo'q", "Kredit karta - bank mablag'ini qarz olishga imkon beradi", "Debit karta faqat xorijda ishlaydi", "Kredit karta bepul"],},
        # Mijozlar xizmati
        {"id": "cs_1", "category": "Mijozlar_xizmati", "question": "Norozi mijoz bilan ishlashda qaysi yondashuv to'g'ri?", "options": ["Muammoni e'tiborsiz qoldirish", "Mijozni tinglash va muammoni hal qilish", "Boshqa xodimga yo'naltirish", "Mijozdan kechirim so'rash va ketish"],},
        {"id": "cs_2", "category": "Mijozlar_xizmati", "question": "Bank siri (bank secrecy) nimani anglatadi?", "options": ["Bank ichki hujjatlarini yashirish", "Mijoz ma'lumotlari maxfiyligini saqlash", "Bankning moliyaviy hisobotlarini yashirish", "Xodimlar ish haqini yashirish"],},
        # Xavfsizlik
        {"id": "sec_1", "category": "Xavfsizlik", "question": "Fishing (phishing) hujumidan qanday himoyalanish mumkin?", "options": ["Har qanday linkni bosish", "Noma'lum manbalardagi havolalarni bosmaslik", "Parolni email orqali yuborish", "Xavfsizlik dasturini o'chirish"],},
        {"id": "sec_2", "category": "Xavfsizlik", "question": "Kuchli parol qanday bo'lishi kerak?", "options": ["Ism va tug'ilgan yil", "Kamida 8 ta belgi, raqam va maxsus belgilar bilan", "Faqat raqamlar", "Bank nomi va yili"],},
    ]
    return {"questions": questions, "total": len(questions)}


@router.post("/submit", response_model=AssessmentResult)
async def submit_assessment(payload: dict, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    answers: dict = payload.get("answers", {})

    # Scoring
    correct = {
        "kyc_1": "B", "kyc_2": "B",
        "aml_1": "B", "aml_2": "C",
        "prod_1": "B", "prod_2": "B",
        "cs_1": "B", "cs_2": "B",
        "sec_1": "B", "sec_2": "B",
    }
    category_map = {
        "kyc": ["kyc_1", "kyc_2"],
        "aml": ["aml_1", "aml_2"],
        "products": ["prod_1", "prod_2"],
        "customer_service": ["cs_1", "cs_2"],
        "security": ["sec_1", "sec_2"],
    }

    scores = {}
    for cat, qids in category_map.items():
        cat_correct = sum(1 for qid in qids if answers.get(qid, "").upper() == correct[qid])
        scores[cat] = (cat_correct / len(qids)) * 10

    overall = sum(scores.values()) / len(scores)

    # Modullarni yomondan yaxshiga tartiblash
    all_modules = db.query(Module).filter(Module.is_active == True).order_by(Module.order_index).all()

    # Learning path: past scoreli modullarni birinchi qo'y
    score_to_cat = {
        "kyc": "KYC",
        "aml": "AML",
        "products": "Mahsulotlar",
        "customer_service": "Mijozlar_xizmati",
        "security": "Xavfsizlik",
    }
    modules_sorted = sorted(all_modules, key=lambda m: scores.get(
        [k for k, v in score_to_cat.items() if v == m.category][0] if m.category in score_to_cat.values() else "kyc", 10
    ))
    learning_path = [m.id for m in modules_sorted]

    daily_plan = []
    for i, m in enumerate(modules_sorted, 1):
        daily_plan.append({"day": i, "module_id": m.id, "module_title": m.title_uz or m.title, "duration_minutes": m.duration_minutes})

    # DB ga saqlash
    from models import Assessment as AssessmentModel
    existing = db.query(AssessmentModel).filter(AssessmentModel.user_id == user.id).first()
    if existing:
        existing.kyc_score = scores["kyc"]
        existing.aml_score = scores["aml"]
        existing.products_score = scores["products"]
        existing.customer_service_score = scores["customer_service"]
        existing.security_score = scores["security"]
        existing.overall_score = overall
        existing.learning_path = learning_path
        existing.daily_plan = daily_plan
        existing.estimated_completion_days = len(learning_path)
    else:
        assessment = AssessmentModel(
            user_id=user.id,
            kyc_score=scores["kyc"],
            aml_score=scores["aml"],
            products_score=scores["products"],
            customer_service_score=scores["customer_service"],
            security_score=scores["security"],
            overall_score=overall,
            learning_path=learning_path,
            daily_plan=daily_plan,
            estimated_completion_days=len(learning_path),
        )
        db.add(assessment)

    # Progress unlocking
    for i, module_id in enumerate(learning_path):
        existing_prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == module_id).first()
        if not existing_prog:
            prog = Progress(
                user_id=user.id,
                module_id=module_id,
                status="unlocked" if i == 0 else "locked",
            )
            db.add(prog)

    db.commit()

    return AssessmentResult(
        kyc_score=scores["kyc"],
        aml_score=scores["aml"],
        products_score=scores["products"],
        customer_service_score=scores["customer_service"],
        security_score=scores["security"],
        overall_score=overall,
        learning_path=learning_path,
        daily_plan=daily_plan,
        estimated_completion_days=len(learning_path),
    )
