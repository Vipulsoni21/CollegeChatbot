from io import BytesIO

import speech_recognition as sr
from gtts import gTTS


def transcribe_wav(raw_bytes: bytes, language_code: str = "en") -> str:
    recognizer = sr.Recognizer()
    with sr.AudioFile(BytesIO(raw_bytes)) as source:
        audio_data = recognizer.record(source)
    return recognizer.recognize_google(audio_data, language=language_code)


def synthesize_mp3(text: str, lang_code: str = "en") -> bytes:
    clean_text = text.replace("**", "").replace("`", "").strip()
    tts = gTTS(text=clean_text, lang=lang_code or "en", slow=False)
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return audio_bytes.read()
