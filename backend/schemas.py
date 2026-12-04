from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    name: str
    course: str


class ChatRequest(BaseModel):
    username: str
    message: str
    language_name: str = "English"
    language_code: str = "en"


class TTSRequest(BaseModel):
    text: str
    lang_code: str = "en"
