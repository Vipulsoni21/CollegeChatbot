from pathlib import Path
import csv
import os
import sys

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel
import speech_recognition as sr

ML_DIR = Path(__file__).resolve().parent
ROOT_DIR = ML_DIR.parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from faq_matcher import LocalFaqMatcher  # noqa: E402
from llm_client import generate_gemini_reply  # noqa: E402
from speech import synthesize_mp3, transcribe_wav  # noqa: E402

load_dotenv(dotenv_path=ROOT_DIR / ".env", override=True)


def _load_default_faqs() -> list[dict]:
    faq_path = ROOT_DIR / "faqs.csv"
    faqs: list[dict] = []
    if not faq_path.exists():
        return faqs
    with faq_path.open("r", encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f)):
            q = (row.get("question") or "").strip()
            a = (row.get("answer") or "").strip()
            if q and a:
                faqs.append({"id": idx + 1, "question": q, "answer": a})
    return faqs


_DEFAULT_FAQS = _load_default_faqs()
_MATCHER = LocalFaqMatcher(_DEFAULT_FAQS)

app = FastAPI(title="CollegeBot ML Service", version="2.0.0")


class MLChatRequest(BaseModel):
    message: str
    language_name: str = "English"
    student: dict
    timetable: dict[str, str]
    faqs: list[dict] | None = None


class MLTTSRequest(BaseModel):
    text: str
    lang_code: str = "en"


@app.get("/ml/health")
def health() -> dict:
    return {"status": "ok", "faqCount": len(_DEFAULT_FAQS)}


@app.post("/ml/chat")
def ml_chat(payload: MLChatRequest) -> dict:
    load_dotenv(dotenv_path=ROOT_DIR / ".env", override=True)
    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    faqs = payload.faqs if payload.faqs is not None else _DEFAULT_FAQS

    gemini_reply, gemini_err = generate_gemini_reply(
        user_query=payload.message,
        language_name=payload.language_name,
        student_data=payload.student,
        faqs=faqs,
        timetable=payload.timetable,
        api_key=api_key,
    )
    if gemini_reply:
        return {"reply": gemini_reply, "engine": "gemini"}

    if gemini_err:
        print(f"[ml-service] Gemini fallback triggered: {gemini_err}")

    matcher = _MATCHER if payload.faqs is None else LocalFaqMatcher(faqs)
    fallback = matcher.reply(payload.message, payload.student, payload.timetable)
    return {"reply": fallback, "engine": "local"}


@app.post("/ml/stt")
async def ml_stt(
    audio: UploadFile = File(...),
    language_code: str = Form("en"),
) -> dict:
    raw_bytes = await audio.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty audio payload.")
    try:
        text = transcribe_wav(raw_bytes, language_code=language_code)
        return {"text": text}
    except sr.UnknownValueError:
        raise HTTPException(status_code=422, detail="Could not understand the audio. Please speak clearly and try again.")
    except sr.RequestError as exc:
        raise HTTPException(status_code=503, detail=f"Speech recognition service unavailable: {exc}")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid audio format (expected WAV PCM): {exc}")


@app.post("/ml/tts")
def ml_tts(payload: MLTTSRequest) -> Response:
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    try:
        mp3_bytes = synthesize_mp3(payload.text, payload.lang_code)
        return Response(content=mp3_bytes, media_type="audio/mpeg")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"TTS generation unavailable: {exc}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001, reload=False)
