from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx, os

from database import get_db
from models import User, Quiz, QuizAttempt, Progress
from auth import oauth2_scheme, get_current_user
from schemas import QuizResult

router = APIRouter(prefix="/quiz", tags=["Quiz"])
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8001")


@router.get("/generate/{module_id}")
async def get_quiz(module_id: int, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    # Progressni tekshirish
    prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == module_id).first()
    if not prog or prog.status == "locked":
        raise HTTPException(status_code=403, detail="Bu modul hali qulflangan")

    # DB da saqlangan savollarni qaytarish (yoki AI dan yangi yaratish)
    existing = db.query(Quiz).filter(Quiz.module_id == module_id).limit(10).all()
    if existing:
        return {"questions": [{"id": q.id, "question": q.question, "options": q.options, "difficulty": q.difficulty} for q in existing]}

    # AI dan yangi savollar yaratish
    from models import Module
    module = db.query(Module).filter(Module.id == module_id).first()
    if not module:
        raise HTTPException(status_code=404, detail="Modul topilmadi")

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(f"{AI_SERVICE_URL}/quiz/generate", json={"module_title": module.title, "module_content": module.content or module.title, "num_questions": 10})
            r.raise_for_status()
            data = r.json()
            questions = data.get("questions", [])
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI quiz xizmati ishlamayapti: {str(e)}")

    # Savollarni DB ga saqlash
    for q in questions:
        quiz = Quiz(
            module_id=module_id,
            question=q["question"],
            options=q["options"],
            correct_answer=q["correct_answer"],
            explanation=q.get("explanation", ""),
            difficulty=q.get("difficulty", "medium"),
        )
        db.add(quiz)
    db.commit()

    return {"questions": [{"id": i, "question": q["question"], "options": q["options"], "difficulty": q.get("difficulty", "medium")} for i, q in enumerate(questions)]}


@router.post("/submit/{module_id}", response_model=QuizResult)
async def submit_quiz(module_id: int, payload: dict, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    employee_id = get_current_user(token)
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    answers: dict = payload.get("answers", {})
    quizzes = db.query(Quiz).filter(Quiz.module_id == module_id).all()
    if not quizzes:
        raise HTTPException(status_code=404, detail="Bu modul uchun savollar topilmadi")

    correct_count = 0
    details = []
    for q in quizzes:
        user_ans = str(answers.get(str(q.id), "")).upper()
        is_correct = user_ans == q.correct_answer.upper()
        if is_correct:
            correct_count += 1
        details.append({
            "question_id": q.id,
            "question": q.question,
            "user_answer": user_ans,
            "correct_answer": q.correct_answer,
            "is_correct": is_correct,
            "explanation": q.explanation,
        })

    score = (correct_count / len(quizzes)) * 100
    passed = score >= 70

    attempt = QuizAttempt(
        user_id=user.id,
        module_id=module_id,
        score=score,
        answers=answers,
        passed=passed,
    )
    db.add(attempt)

    if passed:
        prog = db.query(Progress).filter(Progress.user_id == user.id, Progress.module_id == module_id).first()
        if prog:
            prog.status = "completed"
            prog.completion_percentage = 100.0
            from datetime import datetime
            prog.completed_at = datetime.utcnow()
    db.commit()

    return QuizResult(score=score, passed=passed, correct_count=correct_count, total_questions=len(quizzes), details=details)
