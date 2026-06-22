import os
import json
from typing import List, Optional, Tuple
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import numpy as np
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///../backend/bank_ai.db")

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

# Sentence Transformer modelini yuklash
try:
    from sentence_transformers import SentenceTransformer
    embedding_model = SentenceTransformer("intfloat/multilingual-e5-base")
    EMBEDDING_AVAILABLE = True
except Exception:
    EMBEDDING_AVAILABLE = False
    print("Warning: SentenceTransformer yuklanmadi. Fallback ishlatiladi.")


def get_embedding(text: str) -> List[float]:
    if EMBEDDING_AVAILABLE:
        embedding = embedding_model.encode(f"passage: {text}", normalize_embeddings=True)
        return embedding.tolist()
    return []


def cosine_similarity(a: List[float], b: List[float]) -> float:
    a_arr = np.array(a)
    b_arr = np.array(b)
    if np.linalg.norm(a_arr) == 0 or np.linalg.norm(b_arr) == 0:
        return 0.0
    return float(np.dot(a_arr, b_arr) / (np.linalg.norm(a_arr) * np.linalg.norm(b_arr)))


def add_document_to_kb(document_name: str, text_chunks: List[str], category: str = "general"):
    """Hujjat fragmentlarini knowledge base ga qo'shish."""
    db = SessionLocal()
    try:
        for chunk in text_chunks:
            embedding = get_embedding(chunk)
            db.execute(
                text("""INSERT INTO knowledge_base (document_name, chunk_text, embedding, category)
                        VALUES (:doc, :chunk, :emb, :cat)"""),
                {"doc": document_name, "chunk": chunk, "emb": json.dumps(embedding), "cat": category}
            )
        db.commit()
    finally:
        db.close()


def search_knowledge_base(query: str, top_k: int = 3) -> List[Tuple[str, str, float]]:
    """Savolga eng mos knowledge base fragmentlarini topish."""
    db = SessionLocal()
    try:
        rows = db.execute(
            text("SELECT document_name, chunk_text, embedding FROM knowledge_base")
        ).fetchall()

        if not rows:
            return []

        if EMBEDDING_AVAILABLE:
            query_emb = get_embedding(f"query: {query}")
            scored = []
            for row in rows:
                chunk_emb = json.loads(row.embedding) if isinstance(row.embedding, str) else row.embedding
                if chunk_emb:
                    sim = cosine_similarity(query_emb, chunk_emb)
                    scored.append((row.document_name, row.chunk_text, sim))
            scored.sort(key=lambda x: x[2], reverse=True)
            return scored[:top_k]
        else:
            # Fallback: kalit so'z qidirish
            query_lower = query.lower()
            results = [(r.document_name, r.chunk_text, 1.0) for r in rows if query_lower in r.chunk_text.lower()]
            return results[:top_k]
    finally:
        db.close()


def retrieve_context_for_query(query: str) -> Tuple[List[str], Optional[str]]:
    """RAG uchun kontekst fragmentlarni qaytarish (minimal threshold bilan)."""
    # Threshold: Bank hujjatlari uchun 0.6 kifioya (multilingual-e5-base uchun barqaror chegara)
    MIN_THRESHOLD = 0.6
    
    results = search_knowledge_base(query, top_k=3)
    
    if not results:
        return [], None

    # Faqat thresholddan yuqori natijalarni olish
    filtered_results = [r for r in results if r[2] >= MIN_THRESHOLD]
    
    if not filtered_results:
        return [], None

    chunks = [r[1] for r in filtered_results]
    source = filtered_results[0][0]
    return chunks, source
