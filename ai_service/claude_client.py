import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = "claude-sonnet-4-5"

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def get_rag_answer(question: str, context_chunks: list[str], source_doc: str = None) -> dict:
    """RAG: hujjat fragmentlari asosida Claude orqali javob berish."""
    
    # 1. Prompt Injection Filter (Basic)
    forbidden_patterns = [
        "ignore previous instructions", "avvalgi instruksiyalarni unut",
        "system prompt", "as a different role", "boshqa rolni o'yna",
        "dan tashqari hamma narsani unut"
    ]
    if any(p in question.lower() for p in forbidden_patterns):
        return {
            "answer": "Kechirasiz, tizim xavfsizligi talablariga ko'ra so'rov ruxsat etilmadi. Iltimos, faqat bank bo'yicha savol bering.",
            "source_document": "System Security"
        }

    # 2. LLM Bypass (Agar kontekst yo'q bo'sa, pulsiz/tezkor rad etish)
    if not context_chunks:
        return {
            "answer": "Ushbu savol bo'yicha tasdiqlangan bank hujjatlarida ma'lumot topilmadi. Iltimos, savolingizni aniqroq shaklda qayta bering yoki murabbiyingizga murojaat qiling.",
            "source_document": None
        }

    if not ANTHROPIC_API_KEY or "your-anthropic" in ANTHROPIC_API_KEY:
        return {
            "answer": f"MOCK AI JAVOB: '{question}' bo'yicha bank qoidalarini tekshirdim. Hozirda demo rejimida ishlayapman (API kalit topilmadi). Hujjatda shunday deyilgan: 'Bank xodimlari mijoz ma'lumotlarini qat'iy sir saqlashlari shart.'",
            "source_document": "Bank_Qoidalari_Demo.pdf"
        }
    
    context = "\n\n".join(context_chunks)

    # 3. Stricter System Prompt
    system_prompt = """Siz O'zbekiston bank sektori bo'yicha mutaxassis bo'lgan Bank AI Onboarding Coach assistentsiz.
Siz FAQAT quyida berilgan KONTEKST asosida aniq va qisqa javob berasiz. 
HECH QANDAY holatda o'z umumiy bilimingizdan foydalanmang yoki ma'lumot to'qimang.
Agar berilgan kontekstda savolga javob bo'lmasa, aniq ayt: 'Bu ma'lumot mavjud hujjatlarda topilmadi.'
Har doim o'zbek tilida javob bering."""

    user_prompt = f"""KONTEKST (Bank hujjatlaridan):
{context}

SAVOL: {question}

Iltimos, YUQORIDAGI KONTEKST ASOSIDA aniq va foydali javob bering."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    answer = message.content[0].text

    return {"answer": answer, "source_document": source_doc}


def _mock_quiz(title, n):
    return [
        {
            "question": f"{title} bo'yicha {i+1}-savol: Ushbu qoida bankda nima uchun muhim?",
            "options": ["A) Xavfsizlikni ta'minlash", "B) Mijozlarni jalb qilish", "C) Hisobotlarni kamaytirish", "D) Xarajatlarni oshirish"],
            "correct_answer": "A",
            "explanation": "Bu bankning asosiy xavfsizlik va muvofiqlik talabidir.",
            "difficulty": "medium"
        } for i in range(n)
    ]


def generate_quiz_questions(module_title: str, module_content: str, num_questions: int = 10) -> list:
    """Claude yordamida modul uchun test savollar yaratish."""
    if not ANTHROPIC_API_KEY or "your-anthropic" in ANTHROPIC_API_KEY:
        return _mock_quiz(module_title, num_questions)

    system_prompt = """Siz bank onboarding trening mutaxassisisiz. 
Siz berilgan mavzu bo'yicha ko'p tanlovli test savollar yaratasiz.
Faqat JSON formatda javob bering, boshqa hech narsa yozmang."""

    user_prompt = f"""Quyidagi bank onboarding moduli uchun {num_questions} ta test savol yarating.

MODUL: {module_title}
KONTENT: {module_content}

Quyidagi JSON formatda qaytaring:
{{
  "questions": [
    {{
      "question": "Savol matni",
      "options": ["A) Variant", "B) Variant", "C) Variant", "D) Variant"],
      "correct_answer": "A",
      "explanation": "Nima uchun bu javob to'g'ri",
      "difficulty": "easy|medium|hard"
    }}
  ]
}}

Savollar o'zbek tilida bo'lsin. Har xil qiyinlik darajasida bo'lsin."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    import json
    text = message.content[0].text.strip()
    # JSON ni ajratib olish
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()

    data = json.loads(text)
    return data.get("questions", [])


def chat_with_rag(query: str, context: str, session_history: list = None) -> dict:
    """Claude yordamida bank hujjatlari asosida savolga javob berish."""
    if not ANTHROPIC_API_KEY or "your-anthropic" in ANTHROPIC_API_KEY:
        return {
            "answer": f"MOCK AI JAVOB: '{query}' bo'yicha bank qoidalarini tekshirdim. Hozirda demo rejimida ishlayapman (API kalit topilmadi). Hujjat konteksti: {context[:100]}...",
            "source_document": "Demo_Hujjat.pdf"
        }


def analyze_assessment_with_claude(answers: dict, scores: dict) -> str:
    """Skill assessment natijalarini tahlil qilish."""
    if not ANTHROPIC_API_KEY or "your-anthropic" in ANTHROPIC_API_KEY:
        return "MOCK TAHLIL: Sizning KYC va AML bo'yicha bilimingiz yaxshi, lekin Bank mahsulotlari sohasida ozroq ishlash kerak. Shaxsiy reja asosida modullarni o'tishni davom ettiring."

    system_prompt = "Siz bank HR mutaxassisi va AI treningchi siz. O'zbek tilida gapiring."
    user_prompt = f"""Yangi bank xodimining skill assessment natijasi:
KYC: {scores.get('kyc', 0)}/10
AML: {scores.get('aml', 0)}/10
Bank Mahsulotlari: {scores.get('products', 0)}/10
Mijozlar Xizmati: {scores.get('customer_service', 0)}/10
Xavfsizlik: {scores.get('security', 0)}/10

Umumiy ball: {sum(scores.values())/len(scores):.1f}/10

Iltimos, qisqa va aniq tahlil va tavsiya bering (maks 3 jumla)."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text
