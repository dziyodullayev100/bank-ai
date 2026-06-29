from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone

from database import get_db
from models import User, Progress, Module
from auth import get_current_user
from schemas import DashboardStats

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = current_user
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
def get_modules_progress(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = current_user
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
def complete_module(module_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = current_user
    prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == module_id).first()
    if not prog:
        raise HTTPException(status_code=404, detail="Progress topilmadi")
    if prog.status == "locked":
        raise HTTPException(status_code=403, detail="Bu modul hali qulflangan")

    prog.status = "completed"
    prog.completion_percentage = 100
    prog.completed_at = datetime.now(timezone.utc)

    current_module = db.query(Module).filter(Module.id == module_id).first()
    next_module = None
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

    all_modules = db.query(Module).filter(Module.is_active == True).count()
    completed_count = db.query(Progress).filter(Progress.user_id == user.id, Progress.status == "completed").count() + 1
    if completed_count >= all_modules:
        user.onboarding_completed = True
        user.certificate_issued_at = datetime.now(timezone.utc)

    db.commit()
    return {"message": "Modul muvaffaqiyatli yakunlandi!", "next_module_unlocked": next_module.id if next_module else None}
