from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime


# ---- Auth Schemas ----
class UserLogin(BaseModel):
    employee_id: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    full_name: str
    role: str
    must_change_password: bool
    onboarding_completed: bool


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


# ---- Admin: Foydalanuvchi boshqaruvi ----
class UserCreateByAdmin(BaseModel):
    employee_id: str
    full_name: str
    department: Optional[str] = None
    role: Literal["admin", "employee"] = "employee"


class UserCreateResponse(BaseModel):
    id: int
    employee_id: str
    full_name: str
    temporary_password: str   # FAQAT bir marta javobda ko'rsatiladi!
    must_change_password: bool

    class Config:
        from_attributes = True


class PasswordResetByAdmin(BaseModel):
    new_temporary_password: str   # Admin qo'lda kiritadi


class ToggleStatusResponse(BaseModel):
    id: int
    employee_id: str
    is_active: bool


class UserAdminView(BaseModel):
    id: int
    employee_id: str
    full_name: str
    department: Optional[str]
    role: str
    is_active: bool
    must_change_password: bool
    onboarding_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogOut(BaseModel):
    id: int
    actor_id: Optional[int]
    action: str
    target_user_id: Optional[int]
    timestamp: datetime
    details: Optional[str]

    class Config:
        from_attributes = True


# ---- Legacy (boshqa routerlar uchun saqlab qolindi) ----
class UserOut(BaseModel):
    id: int
    employee_id: str
    full_name: str
    department: Optional[str]
    role: str
    is_active: bool
    must_change_password: bool
    onboarding_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Assessment Schemas ----
class AssessmentAnswer(BaseModel):
    question_id: str
    answer: str


class AssessmentSubmit(BaseModel):
    answers: List[AssessmentAnswer]


class AssessmentResult(BaseModel):
    kyc_score: float
    aml_score: float
    products_score: float
    customer_service_score: float
    security_score: float
    overall_score: float
    learning_path: List[int]
    daily_plan: List[Dict[str, Any]]
    estimated_completion_days: int


# ---- Progress Schemas ----
class ProgressOut(BaseModel):
    module_id: int
    module_title: str
    status: str
    completion_percentage: float
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_modules: int
    completed_modules: int
    overall_progress_percentage: float
    current_streak_days: int
    onboarding_completed: bool


# ---- Chat Schemas ----
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    source_document: Optional[str]
    session_id: int


# ---- Quiz Schemas ----
class QuizQuestion(BaseModel):
    id: int
    question: str
    options: List[str]
    difficulty: str


class QuizSubmit(BaseModel):
    module_id: int
    answers: Dict[int, str]   # {question_id: selected_answer}


class QuizResult(BaseModel):
    score: float
    passed: bool
    correct_count: int
    total_questions: int
    details: List[Dict[str, Any]]


# ---- Module Schemas ----
class ModuleOut(BaseModel):
    id: int
    title: str
    title_uz: Optional[str]
    description: Optional[str]
    category: str
    order_index: int
    duration_minutes: int
    is_active: bool

    class Config:
        from_attributes = True
