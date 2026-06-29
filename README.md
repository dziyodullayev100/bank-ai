# Bank AI Onboarding Coach — Stitch v2 (Obsidian Glass)

Bu loyiha bank xodimlarini onboarding (o'rganish) jarayonini avtomatlashtirish va AI yordamida o'qitish uchun mo'ljallangan.

---

## ✨ Yangi Dizayn: Obsidian Glass (Stitch v2)

Loyiha premium darajadagi **Obsidian Glass** dizayn tizimi bilan to'liq yangilandi:
- **Glassmorphism:** Shaffof interfeys, "shisha" effektlari va blur backdrop.
- **Dark/Light Mode:** Avtomatik saqlanadigan mavzular (Persisted in localStorage).
- **Uzbek Localization:** Barcha UI elementlari to'liq o'zbek tiliga o'girildi.
- **Micro-animations:** Obsidian Glow va ambient yoritish effektlari.

---

## 🛠️ Texnologiyalar

- **Frontend:** React + Vite, Obsidian Glass CSS Framework.
- **Backend:** FastAPI (Python 3.10+), SQLAlchemy (SQLite).
- **AI Engine:** RAG (Retrieval-Augmented Generation) so'rovlar bazasi.
- **Audit Logs:** Xavfsizlik uchun barcha xatti-harakatlarni kuzatish.

---

## 🚀 Ishga tushirish

### 🐳 Docker orqali (tavsiya qilinadi)
1. Docker Desktop ishga tushiring.
2. Terminalda:
   ```bash
   docker-compose up
   ```

### 💻 Lokal (Docker-siz)
1. `start.bat` faylini ikki marta bosing.

---

## 🔑 Kirish Ma'lumotlari

Birinchi marotaba kirish uchun (admin sifatida):
- **User ID:** `admin`
- **Parol:** `ChangeMe123!`

*Eslatma: Birinchi kirganingizda tizim parolni o'zgartirishni talab qiladi.*

---

## 🏗️ Arxitektura

1. `frontend/` — Obsidian Glass UI.
2. `backend/` — Asosiy mantiq, Auth va Ma'lumotlar bazasi.
3. `ai_service/` — RAG va AI modullari.
4. `documents/` — Bank ichki hujjatlari (AI o'rganishi uchun).

---
© 2026 Bank AI Onboarding Project. Barcha huquqlar himoyalangan.
