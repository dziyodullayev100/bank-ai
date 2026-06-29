from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

from database import init_db
from routers import auth_router, assessment_router, progress_router, chat_router, quiz_router

app = FastAPI(
    title="Bank AI Onboarding Coach — Backend API",
    description="Bank xodimlari onboarding tizimi uchun backend API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(assessment_router.router)
app.include_router(progress_router.router)
app.include_router(chat_router.router)
app.include_router(quiz_router.router)


@app.on_event("startup")
async def startup_event():
    init_db()

    from database import SessionLocal
    from models import Module, User, AuditLog
    from auth import get_password_hash

    db = SessionLocal()
    try:
        # ── Super Admin seed / sync ──────────────────────────────────
        admin_username = os.getenv("SUPERADMIN_USERNAME", "admin")
        admin_password = os.getenv("SUPERADMIN_PASSWORD", "ChangeMe123!")
        
        admin = db.query(User).filter(User.role == "admin").first()
        
        if not admin:
            super_admin = User(
                employee_id=admin_username,
                full_name="Super Admin",
                role="admin",
                is_active=True,
                must_change_password=True,
                hashed_password=get_password_hash(admin_password),
            )
            db.add(super_admin)
            db.commit()
            print(f"[SEED] Super Admin yaratildi: {admin_username}")
        else:
            # 🔄 SYNC: Parol .env bilan mos kelmasa yangilaymiz (masalan, foydalanuvchi .env'da o'zgartirgan bo'lsa)
            from auth import verify_password
            if not verify_password(admin_password, admin.hashed_password):
                admin.hashed_password = get_password_hash(admin_password)
                admin.employee_id = admin_username # ID ham o'zgargan bo'lishi mumkin
                db.commit()
                print(f"[SYNC] Super Admin paroli yangilandi (.env bo'yicha)")

        # ── Demo modullar seed ────────────────────────────────────────
        if db.query(Module).count() == 0:
            modules_data = [
                {"title": "KYC Fundamentals", "title_uz": "KYC Asoslari", "category": "KYC", "order_index": 1, "duration_minutes": 30, "content": "Know Your Customer — mijoz kimligini tasdiqlash va xavfni baholash jarayoni."},
                {"title": "AML Compliance", "title_uz": "AML Muvofiqligi", "category": "AML", "order_index": 2, "duration_minutes": 30, "content": "Pul yuvishga qarshi kurash — shubhali operatsiyalarni aniqlash va hisobot berish."},
                {"title": "Bank Products", "title_uz": "Bank Mahsulotlari", "category": "Mahsulotlar", "order_index": 3, "duration_minutes": 30, "content": "Omonat, kredit, kreditkarta, investisiya va boshqa bank mahsulotlari."},
                {"title": "Customer Service", "title_uz": "Mijozlar Xizmati", "category": "Mijozlar_xizmati", "order_index": 4, "duration_minutes": 30, "content": "Mijozlar bilan muloqot, muammolarni hal qilish, bank siri."},
                {"title": "Cybersecurity", "title_uz": "Kiberxavfsizlik", "category": "Xavfsizlik", "order_index": 5, "duration_minutes": 30, "content": "Fishing, parol xavfsizligi, ma'lumotlarni himoya qilish."},
            ]
            for m_data in modules_data:
                db.add(Module(**m_data))
            db.commit()
    finally:
        db.close()


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "bank-ai-backend"}


@app.get("/")
def root():
    return {"message": "Bank AI Onboarding Coach Backend API", "docs": "/docs"}
