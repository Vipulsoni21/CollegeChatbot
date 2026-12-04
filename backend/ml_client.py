import sys

import requests

from .config import ML_SERVICE_DIR, get_gemini_api_key, get_ml_service_url, load_faqs

if str(ML_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(ML_SERVICE_DIR))

from faq_matcher import LocalFaqMatcher  # noqa: E402
from llm_client import generate_gemini_reply  # noqa: E402
from speech import synthesize_mp3, transcribe_wav  # noqa: E402

_FAQS = load_faqs()
_MATCHER = LocalFaqMatcher(_FAQS)


def generate_chat_reply(
    message: str,
    language_name: str,
    student: dict,
    timetable: dict[str, str],
) -> str:
    """Delegate chat generation to ml-service over HTTP if running, else execute ml-service in-process."""
    ml_url = get_ml_service_url()
    try:
        resp = requests.post(
            f"{ml_url}/ml/chat",
            json={
                "message": message,
                "language_name": language_name,
                "student": student,
                "timetable": timetable,
                "faqs": _FAQS,
            },
            timeout=50,
        )
        if resp.status_code == 200:
            data = resp.json()
            if data.get("reply"):
                return data["reply"]
    except requests.RequestException:
        pass

    api_key = get_gemini_api_key()
    gemini_reply, gemini_err = generate_gemini_reply(
        user_query=message,
        language_name=language_name,
        student_data=student,
        faqs=_FAQS,
        timetable=timetable,
        api_key=api_key,
    )
    if gemini_reply:
        return gemini_reply

    if gemini_err:
        print(f"[backend->ml] Gemini fallback triggered: {gemini_err}")

    return _MATCHER.reply(message, student, timetable)


def run_stt(raw_bytes: bytes, language_code: str) -> str:
    ml_url = get_ml_service_url()
    try:
        resp = requests.post(
            f"{ml_url}/ml/stt",
            files={"audio": ("voice.wav", raw_bytes, "audio/wav")},
            data={"language_code": language_code},
            timeout=20,
        )
        if resp.status_code == 200:
            return resp.json()["text"]
    except requests.RequestException:
        pass

    return transcribe_wav(raw_bytes, language_code=language_code)


def run_tts(text: str, lang_code: str) -> bytes:
    ml_url = get_ml_service_url()
    try:
        resp = requests.post(
            f"{ml_url}/ml/tts",
            json={"text": text, "lang_code": lang_code},
            timeout=20,
        )
        if resp.status_code == 200:
            return resp.content
    except requests.RequestException:
        pass

    return synthesize_mp3(text, lang_code=lang_code)
