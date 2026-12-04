import sqlite3
import sys
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
import speech_recognition as sr

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.config import DB_PATH, FRONTEND_DIR, SUPPORTED_LANGUAGES, load_faqs  # noqa: E402
from backend.database import (  # noqa: E402
    authenticate_student,
    build_structured_timetable,
    create_student,
    ensure_database,
    get_course_timetable_raw,
    get_courses_list,
    get_student_by_username,
)
from backend.ml_client import generate_chat_reply, run_stt, run_tts  # noqa: E402
from backend.schemas import ChatRequest, LoginRequest, RegisterRequest, TTSRequest  # noqa: E402

FAQS = load_faqs()

app = FastAPI(title="College Voice Chatbot API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    ensure_database()


@app.get("/api/health")
def health_check() -> dict:
    return {
        "status": "ok",
        "databaseExists": DB_PATH.exists(),
        "faqCount": len(FAQS),
    }


@app.get("/api/languages")
def get_languages() -> dict:
    return {"languages": SUPPORTED_LANGUAGES}


@app.get("/api/courses")
def get_courses() -> dict:
    return {"courses": get_courses_list()}


@app.post("/api/login")
def login(payload: LoginRequest) -> dict:
    student = authenticate_student(payload.username, payload.password)
    if not student:
        raise HTTPException(status_code=401, detail="Invalid username or password.")
    return {"student": student}


@app.post("/api/register")
def register(payload: RegisterRequest) -> dict:
    if not payload.username.strip() or not payload.password or not payload.name.strip():
        raise HTTPException(status_code=400, detail="All fields are required.")
    try:
        student = create_student(payload.username, payload.password, payload.name, payload.course)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Username already exists.")
    return {"student": student}


@app.get("/api/student/{username}")
def get_student(username: str) -> dict:
    student = get_student_by_username(username)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found.")
    return {"student": student}


@app.get("/api/timetable/{course:path}")
def get_timetable(course: str) -> dict:
    structured = build_structured_timetable(course)
    if not structured["days"]:
        raise HTTPException(status_code=404, detail=f"Timetable not found for course: {course}")
    return structured


@app.get("/api/faqs")
def get_faqs() -> dict:
    return {"faqs": FAQS}


@app.post("/api/chat")
def chat(payload: ChatRequest) -> dict:
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    student = get_student_by_username(payload.username)
    if not student:
        raise HTTPException(status_code=404, detail="Student session not found. Please log in again.")

    timetable = get_course_timetable_raw(student["course"])
    reply = generate_chat_reply(
        message=message,
        language_name=payload.language_name,
        student=student,
        timetable=timetable,
    )
    return {"reply": reply}


@app.post("/api/stt")
async def speech_to_text(
    audio: UploadFile = File(...),
    language_code: str = Form("en"),
) -> dict:
    raw_bytes = await audio.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty audio payload.")
    try:
        transcript = run_stt(raw_bytes, language_code=language_code)
        return {"text": transcript}
    except sr.UnknownValueError:
        raise HTTPException(status_code=422, detail="Could not understand the audio. Please speak clearly and try again.")
    except sr.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"Speech recognition service unavailable: {exc}")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid audio format (expected WAV PCM): {exc}")


@app.post("/api/tts")
def text_to_speech(payload: TTSRequest) -> Response:
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    try:
        mp3_bytes = run_tts(payload.text, payload.lang_code)
        return Response(content=mp3_bytes, media_type="audio/mpeg")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"TTS generation unavailable: {exc}")


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_index():
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend not found.")
    return FileResponse(index_file)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
