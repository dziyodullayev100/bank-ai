from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, JSON
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime, timezone


def utcnow():
    """Timezone-aware UTC datetime"""
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=True)
    department = Column(String(100))
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    must_change_password = Column(Boolean, default=True, nullable=False)
    role = Column(String(50), default="employee", nullable=False)
    onboarding_completed = Column(Boolean, default=False)
    certificate_issued_at = Column(DateTime(timezone=True), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)

    assessments = relationship("Assessment", back_populates="user")
    progresses = relationship("Progress", back_populates="user")
    chat_sessions = relationship("ChatSession", back_populates="user")
    quiz_attempts = relationship("QuizAttempt", back_populates="user")


class AuditLog(Base):
    """Admin amallari jurnali — bank xavfsizligi uchun."""
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    actor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    target_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow, index=True)
    details = Column(String(500), nullable=True)


class Module(Base):
    __tablename__ = "modules"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    title_uz = Column(String(200))
    description = Column(Text)
    category = Column(String(100))
    order_index = Column(Integer, default=0)
    duration_minutes = Column(Integer, default=30)
    content = Column(Text)
    is_active = Column(Boolean, default=True)

    progresses = relationship("Progress", back_populates="module")
    quizzes = relationship("Quiz", back_populates="module")


class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kyc_score = Column(Float, default=0)
    aml_score = Column(Float, default=0)
    products_score = Column(Float, default=0)
    customer_service_score = Column(Float, default=0)
    security_score = Column(Float, default=0)
    overall_score = Column(Float, default=0)
    learning_path = Column(JSON)
    daily_plan = Column(JSON)
    estimated_completion_days = Column(Integer, default=14)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="assessments")


class Progress(Base):
    __tablename__ = "progress"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), default="locked")
    completion_percentage = Column(Float, default=0)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    time_spent_minutes = Column(Integer, default=0)

    user = relationship("User", back_populates="progresses")
    module = relationship("Module", back_populates="progresses")


class ChatSession(Base):
    __tablename__ = "chat_sessions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    source_document = Column(String(200))
    created_at = Column(DateTime(timezone=True), default=utcnow)

    session = relationship("ChatSession", back_populates="messages")


class Quiz(Base):
    __tablename__ = "quizzes"
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)
    correct_answer = Column(String(5), nullable=False)
    explanation = Column(Text)
    difficulty = Column(String(20), default="medium")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    module = relationship("Module", back_populates="quizzes")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    module_id = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False, index=True)
    score = Column(Float, nullable=False)
    answers = Column(JSON)
    passed = Column(Boolean, default=False)
    attempted_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="quiz_attempts")


class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    id = Column(Integer, primary_key=True, index=True)
    document_name = Column(String(300), nullable=False)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(JSON)
    category = Column(String(100))
    page_number = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=utcnow)
