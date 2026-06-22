from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

from claude_client import get_rag_answer, generate_quiz_questions, analyze_assessment_with_claude
from rag_engine import retrieve_context_for_query

app = FastAPI(
    title="Bank AI Onboarding Coach — AI Service",
    description="RAG, Quiz Generation va Assessment Analysis uchun AI Microservice",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RAGRequest(BaseModel):
    question: str
    user_id: Optional[int] = None


class QuizGenerateRequest(BaseModel):
    module_title: str
    module_content: str
    num_questions: int = 10


class AssessmentAnalysisRequest(BaseModel):
    answers: dict
    scores: dict


@app.post("/rag/query")
async def rag_query(request: RAGRequest):
    """Bank hujjatlaridan RAG orqali javob berish."""
    context_chunks, source_doc = retrieve_context_for_query(request.question)
    result = get_rag_answer(request.question, context_chunks, source_doc)
    return result


@app.post("/quiz/generate")
async def quiz_generate(request: QuizGenerateRequest):
    """Modul uchun AI tomonidan test savollar yaratish."""
    questions = generate_quiz_questions(
        module_title=request.module_title,
        module_content=request.module_content,
        num_questions=request.num_questions,
    )
    return {"questions": questions}


@app.post("/assessment/analyze")
async def assessment_analyze(request: AssessmentAnalysisRequest):
    """Assessment natijalarini Claude orqali tahlil qilish."""
    analysis = analyze_assessment_with_claude(request.answers, request.scores)
    return {"analysis": analysis}


@app.post("/documents/upload")
async def upload_document(payload: dict):
    """Bank hujjatlarini knowledge base ga qo'shish."""
    from rag_engine import add_document_to_kb
    doc_name = payload.get("document_name", "Noma'lum hujjat")
    chunks = payload.get("chunks", [])
    category = payload.get("category", "general")
    if not chunks:
        raise HTTPException(status_code=400, detail="chunks bo'sh bo'lishi mumkin emas")
    add_document_to_kb(doc_name, chunks, category)
    return {"message": f"{len(chunks)} ta fragment qo'shildi", "document": doc_name}


@app.get("/health")
def health():
    return {"status": "ok", "service": "bank-ai-ai-service"}
