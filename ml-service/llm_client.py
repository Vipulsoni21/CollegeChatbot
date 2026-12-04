import os
from typing import Optional

import requests

GEMINI_MODELS = [
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]


def build_system_instruction(
    language_name: str,
    student_data: dict,
    faqs: list[dict],
    timetable: dict[str, str],
) -> str:
    faq_text = "\n".join(f"{item['question']}: {item['answer']}" for item in faqs)
    timetable_text = "\n".join(f"{day}: {schedule}" for day, schedule in timetable.items())

    return f"""
You are CollegeBot, a helpful and polite college chatbot assistant.

Student Info:
- Name: {student_data['name']}
- Fee Status: {student_data['fee_status']}
- Course: {student_data['course']}

General FAQs:
{faq_text}

Student Timetable:
{timetable_text}

CRITICAL RULES:
1. The user's preferred language is {language_name}.
2. Understand the user's query regardless of the language.
3. Reply ONLY in {language_name} (every word of your response must be in {language_name}).
4. Keep answers concise, accurate, and polite.
5. Do not provide information about other students.
6. If the user asks for the full timetable, remind them they can also view the grid in the Timetable panel.
""".strip()


def generate_gemini_reply(
    user_query: str,
    language_name: str,
    student_data: dict,
    faqs: list[dict],
    timetable: dict[str, str],
    api_key: Optional[str] = None,
) -> tuple[Optional[str], Optional[str]]:
    key = (api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    if not key:
        return None, "GEMINI_API_KEY is not configured in .env"

    system_instruction = build_system_instruction(language_name, student_data, faqs, timetable)
    payload = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": user_query}]}],
        "generationConfig": {"temperature": 0.4},
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": key,
    }

    last_error = None
    for model_name in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=45)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates") or []
                if candidates:
                    parts = (candidates[0].get("content") or {}).get("parts") or []
                    text = "".join(p.get("text", "") for p in parts).strip()
                    if text:
                        return text, None
            else:
                err_msg = resp.text[:300]
                last_error = f"{model_name} HTTP {resp.status_code}: {err_msg}"
        except Exception as exc:
            last_error = f"{model_name}: {exc}"
            continue

    return None, last_error or "Gemini request failed"
