# 🏦 Bank AI Onboarding Coach — Loyiha Tafsiloti

## 🌟 Loyiha haqida Umumiy Ma'lumot
**Bank AI Onboarding Coach** — bu bankning yangi xodimlarini ish jarayoniga moslashishini (onboarding) tezlashtirish va ularning bilim darajasini avtomatlashtirilgan tarzda oshirish uchun mo'ljallangan innovatsion AI platformadir.

Tizim har bir xodimga individual yondashadi, ularning kuchli va kuchsiz tomonlarini tahlil qiladi va shunga mos ravishda o'quv rejasini shakllantiradi.

---

## 🛠 Loyiha nima qiladi? (Asosiy Funksiyalar)

### 1. 📊 Aqlli Bilim Baholash (Skill Assessment)
Xodim ishni boshlashdan oldin 5 ta yo'nalish bo'yicha (KYC, AML, Bank Mahsulotlari, Mijozlar Xizmati, Xavfsizlik) testdan o'tadi. Natijalar interaktiv **Radar Chart** shaklida ko'rsatiladi.

### 2. 🤖 AI Coach (RAG Chat)
Xodim bankning ichki me'yoriy hujjatlari, qoidalari va yo'riqnomalari bo'yicha savol berishi mumkin. AI faqat bank hujjatlari asosida (RAG texnologiyasi yordamida) aniq va ishonchli javob qaytaradi.

### 3. 📝 Avtomatik Test Yaratish (AI Quiz Generator)
Har bir o'quv moduli yakunida AI xodimning aynan o'sha mavzudagi bilimini tekshirish uchun o'z vaqtida (on-the-fly) yangi test savollarini shakllantiradi. Bu testlar doimiy yangilanib turadi.

### 4. 📈 Progress Monitoring
Dashboard orqali xodim o'zining rivojlanish darajasini kuzatishi, qaysi modullarni tugatganini va navbatdagi qaysi bilimlar kerakligini ko'rishi mumkin.

### 5. 📜 Sertifikatlash
Barcha modullarni muvaffaqiyatli topshirgan xodimlarga avtomatik tarzda tizim tomonidan sertifikat taqdim etiladi.

---

## 🚀 Texnologik Stack

- **Frontend:** React + Vite (zamonaviy, tez va premium interfeys uchun).
- **Backend:** FastAPI (Python) — yuqori samarali API xizmati.
- **AI Microservice:** 
  - **Claude 3.5 Sonnet (Anthropic)** — Muloqot va tahlil uchun.
  - **RAG (Retrieval Augmented Generation)** — Bank hujjatlarini bazasidan qidirish uchun.
  - **Sentence Transformers** — Matnlarni vektor ko'rinishiga o'tkazish (embedding) uchun.
- **Ma'lumotlar Bazasi:** SQLite (Lokal testlar uchun qulaylik yaratilgan).
- **Infratuzilma:** Docker yordamida konteynerlashtirish imkoniyati mavjud.

---

## 📂 Loyiha Tuzilishi

1. **`frontend/`**: Jizomoniy va foydalanuvchi interfeysi.
2. **`backend/`**: Biznes mantiq, auth va ma'lumotlar bazasi bilan ishlash.
3. **`ai_service/`**: AI mantiqi, RAG dvigateli va test generatori.
4. **`knowledge_base/`**: Bankka tegishli PDF/TXT hujjatlar (AI uchun bilim manbai).

---

## ✅ Loyihaning Afzalliklari
*   **Vaqtni tejash:** HR va murabbiylar vaqtini yangi xodimlarga o'rgatishdan ozod qiladi.
*   **Aniq ma'lumot:** AI faqat tasdiqlangan hujjatlar asosida javob beradi (hallucinatsiyalar oldi olingan).
*   **Shaxsiylashtirish:** Har bir xodim o'zining tezligida va o'zining ehtiyojidan kelib chiqib o'rganadi.

---
*Ushbu loyiha bank tizimini raqamlashtirish va sun'iy intellektni biznesga integratsiya qilishning mukammal namunasidir.*
