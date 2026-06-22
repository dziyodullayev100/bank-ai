from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User, Progress, Module
from auth import oauth2_scheme, get_current_user
from schemas import DashboardStats

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    all_modules = db.query(Module).filter(Module.is_active == True).count()
    user_progress = db.query(Progress).filter(Progress.user_id == user.id).all()
    completed = sum(1 for p in user_progress if p.status == "completed")
    overall_pct = (completed / all_modules * 100) if all_modules > 0 else 0

    return DashboardStats(
        total_modules=all_modules,
        completed_modules=completed,
        overall_progress_percentage=round(overall_pct, 1),
        current_streak_days=0,
        onboarding_completed=user.onboarding_completed,
    )


@router.get("/modules")
def get_modules_progress(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    modules = db.query(Module).filter(Module.is_active == True).order_by(Module.order_index).all()
    result = []
    for m in modules:
        prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == m.id).first()
        result.append({
            "module_id": m.id,
            "title": m.title,
            "title_uz": m.title_uz,
            "category": m.category,
            "duration_minutes": m.duration_minutes,
            "status": prog.status if prog else "locked",
            "completion_percentage": prog.completion_percentage if prog else 0,
        })
    return {"modules": result}


@router.post("/module/{module_id}/complete")
def complete_module(module_id: int, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == module_id).first()
    if not prog:
        raise HTTPException(status_code=404, detail="Progress topilmadi")
    if prog.status == "locked":
        raise HTTPException(status_code=403, detail="Bu modul hali qulflangan")

    from datetime import datetime
    prog.status = "completed"
    prog.completion_percentage = 100
    prog.completed_at = datetime.utcnow()

    # Keyingi modulni ochish
    current_module = db.query(Module).filter(Module.id == module_id).first()
    if current_module:
        next_module = db.query(Module).filter(
            Module.order_index > current_module.order_index,
            Module.is_active == True
        ).order_by(Module.order_index).first()
        if next_module:
            next_prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == next_module.id).first()
            if next_prog:
                next_prog.status = "unlocked"
            else:
                db.add(Progress(user_id=user.id, module_id=next_module.id, status="unlocked"))

    # Barcha modullar tugaganini tekshirish
    all_modules = db.query(Module).filter(Module.is_active == True).count()
    completed_count = db.query(Progress).filter(Progress.user_id == user.id, Progress.status == "completed").count() + 1
    if completed_count >= all_modules:
        user.onboarding_completed = True
        from datetime import datetime
        user.certificate_issued_at = datetime.utcnow()

    db.commit()
    return {"message": "Modul muvaffaqiyatli yakunlandi!", "next_module_unlocked": next_module.id if next_module else None}
