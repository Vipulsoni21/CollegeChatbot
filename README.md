# 🎓 College Voice Chatbot

An **AI-powered multilingual college chatbot** organized into three clean layers: **`frontend`**, **`backend`**, and **`ml-service`**.

---

## 📁 Project Structure
```text
CollegeChatbot-main/
├── frontend/               # React 18 UI (components, styles, WAV audio utilities)
├── backend/                # FastAPI Core API (auth, SQLite students/timetables, FAQs, ML orchestration)
├── ml-service/             # AI & Speech Service (Gemini LLM client, TF-IDF matcher, STT & TTS)
├── .env                    # GEMINI_API_KEY configuration (backend-only)
├── faqs.csv                # Campus FAQ knowledge base
├── students.db             # SQLite database (students & timetables)
├── requirements.txt
└── run.py                  # Single-command launcher for the app
```

---

## ⚡ Setup & Run

1. Add your Gemini API key in `.env`:
   ```env
   GEMINI_API_KEY=your-gemini-api-key
   ```

2. Run the project (single-command mode — `backend` invokes `ml-service` automatically):
   ```bash
   /usr/local/bin/python3 run.py
   ```
   *(Or if using `.venv`, run `.venv/bin/pip install -r requirements.txt` first, then `.venv/bin/python3 run.py`.)*

3. Optional — run `ml-service` as an independent microservice on port `8001`:
   ```bash
   # Terminal 1
   /usr/local/bin/python3 ml-service/app.py
   # Terminal 2
   /usr/local/bin/python3 backend/main.py
   ```

4. Open **http://127.0.0.1:8000** in your browser and register a student account under **New Student**.
