import secrets
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from models import User, AuditLog
from auth import verify_password, get_password_hash, create_access_token, oauth2_scheme
from schemas import (
    LoginResponse, ChangePasswordRequest,
    UserCreateByAdmin, UserCreateResponse,
    PasswordResetByAdmin, ToggleStatusResponse,
    UserAdminView, AuditLogOut, UserOut,
)
from jose import JWTError, jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey123")
ALGORITHM = "HS256"

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ─────────────────────────────────────────────────────────
# Dependency helpers
# ─────────────────────────────────────────────────────────

from auth import verify_password, get_password_hash, create_access_token, oauth2_scheme, get_current_user, pwd_context

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Faqat admin rolga ega foydalanuvchilar uchun."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Faqat administrator uchun ruxsat berilgan")
    return current_user


def _add_audit(db: Session, actor_id: int, action: str, target_id: int = None, details: str = None):
    log = AuditLog(actor_id=actor_id, action=action, target_user_id=target_id, details=details)
    db.add(log)


# ─────────────────────────────────────────────────────────
# PUBLIC ENDPOINT — faqat login
# ─────────────────────────────────────────────────────────

@router.post("/login", response_model=LoginResponse)
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Foydalanuvchi tizimga kiradi. must_change_password True bo'lsa frontend majburlaydi."""
    user = db.query(User).filter(User.employee_id == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        # 📋 COMPLIANCE: Failed login attempt logging
        if user:
            _add_audit(db, user.id, "failed_login", user.id, f"Wrong password for {form_data.username}")
            db.commit()
        raise HTTPException(status_code=401, detail="Employee ID yoki parol noto'g'ri")

    if not user.is_active:
        _add_audit(db, user.id, "login_blocked", user.id, f"Blocked user tried to login: {form_data.username}")
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hisobingiz bloklangan. Administratorga murojaat qiling.",
        )

    # 🛡️ SECURITY: Password Hash Upgrade (sha256_crypt -> bcrypt)
    if pwd_context.needs_update(user.hashed_password):
        user.hashed_password = get_password_hash(form_data.password)
        db.add(user)
        # Audit log ham qo'shamiz (hash upgrade bo'lgani haqida)
        _add_audit(db, user.id, "password_hash_upgrade", user.id, "Hash upgraded to bcrypt")

    token = create_access_token({"sub": user.employee_id, "user_id": user.id, "role": user.role})
    
    # 🍪 SECURITY: Set HttpOnly Cookie
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60 * 60 * 8, # 8 soat
        expires=60 * 60 * 8,
        samesite="lax",
        secure=False, # Dev muhitda False, productionda True qilish kerak
    )

    # 📋 COMPLIANCE: Successful login logging
    _add_audit(db, user.id, "login_success", user.id)
    db.commit()

    return LoginResponse(
        access_token=token,
        user_id=user.id,
        full_name=user.full_name,
        role=user.role,
        must_change_password=user.must_change_password,
        onboarding_completed=user.onboarding_completed,
    )


# ─────────────────────────────────────────────────────────
# USER endpoint — parolni o'zgartirish
# ─────────────────────────────────────────────────────────

@router.post("/change-password", status_code=200)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Foydalanuvchi o'z parolini o'zgartiradi (birinchi kirish yoki ixtiyoriy)."""
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Joriy parol noto'g'ri")
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="Yangi parol kamida 8 belgidan iborat bo'lishi kerak")

    current_user.hashed_password = get_password_hash(payload.new_password)
    current_user.must_change_password = False
    db.commit()
    return {"message": "Parol muvaffaqiyatli o'zgartirildi"}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    """Joriy foydalanuvchi ma'lumotlari."""
    return current_user


@router.post("/logout")
def logout(response: Response):
    """Cookie'ni o'chiradi va foydalanuvchini tizimdan chiqaradi."""
    response.delete_cookie("access_token")
    return {"message": "Tizimdan chiqildi"}


# ─────────────────────────────────────────────────────────
# ADMIN endpoints
# ─────────────────────────────────────────────────────────

@router.post("/admin/create-user", response_model=UserCreateResponse, status_code=201)
def admin_create_user(
    user_data: UserCreateByAdmin,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin yangi xodim yaratadi. Vaqtinchalik parol FAQAT shu javobda ko'rsatiladi."""
    existing = db.query(User).filter(User.employee_id == user_data.employee_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"'{user_data.employee_id}' ID allaqachon mavjud")

    # Xavfsiz tasodifiy parol (secrets moduli ishlatiladi, random emas)
    temp_password = secrets.token_urlsafe(9)  # 12 ta belgili URL-safe parol

    new_user = User(
        employee_id=user_data.employee_id,
        full_name=user_data.full_name,
        department=user_data.department,
        role=user_data.role,
        hashed_password=get_password_hash(temp_password),
        is_active=True,
        must_change_password=True,
        created_by=admin.id,
    )
    db.add(new_user)
    db.flush()  # ID olish uchun

    _add_audit(db, admin.id, "create_user", new_user.id, f"username={user_data.employee_id}, role={user_data.role}")
    db.commit()
    db.refresh(new_user)

    return UserCreateResponse(
        id=new_user.id,
        employee_id=new_user.employee_id,
        full_name=new_user.full_name,
        temporary_password=temp_password,   # Faqat SHU SAFAR ko'rsatiladi
        must_change_password=True,
    )


@router.post("/admin/reset-password/{user_id}", status_code=200)
def admin_reset_password(
    user_id: int,
    payload: PasswordResetByAdmin,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin xodim parolini reset qiladi. Admin yangi vaqtinchalik parolni o'zi kiritadi."""
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    if len(payload.new_temporary_password) < 6:
        raise HTTPException(status_code=400, detail="Parol kamida 6 belgidan iborat bo'lishi kerak")

    target.hashed_password = get_password_hash(payload.new_temporary_password)
    target.must_change_password = True

    _add_audit(db, admin.id, "reset_password", target.id, f"target={target.employee_id}")
    db.commit()
    return {"message": f"'{target.employee_id}' foydalanuvchisining paroli reset qilindi", "must_change_password": True}


@router.post("/admin/toggle-status/{user_id}", response_model=ToggleStatusResponse)
def admin_toggle_status(
    user_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Xodimni faol/nofaol qiladi. Admin o'z-o'zini bloklay olmaydi."""
    if admin.id == user_id:
        raise HTTPException(status_code=400, detail="O'zingizni bloklay olmaysiz")

    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    target.is_active = not target.is_active
    action = "activate_user" if target.is_active else "deactivate_user"
    _add_audit(db, admin.id, action, target.id, f"target={target.employee_id}, is_active={target.is_active}")
    db.commit()

    return ToggleStatusResponse(id=target.id, employee_id=target.employee_id, is_active=target.is_active)


@router.get("/admin/users", response_model=List[UserAdminView])
def admin_list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Barcha foydalanuvchilar ro'yxati (admin uchun)."""
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/admin/audit-logs", response_model=List[AuditLogOut])
def admin_audit_logs(
    limit: int = 50,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """So'nggi N ta audit yozuvi."""
    return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()
