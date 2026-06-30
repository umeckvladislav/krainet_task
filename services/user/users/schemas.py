from pydantic import BaseModel, Field, field_validator


class RegisterRequest(BaseModel):
    phone: str = Field(min_length=5, max_length=20)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned.lstrip('+')}"
        return cleaned


class VerifyOTPRequest(BaseModel):
    phone: str
    code: str = Field(min_length=4, max_length=8)

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned.lstrip('+')}"
        return cleaned


class LoginRequest(BaseModel):
    phone: str
    password: str

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned.lstrip('+')}"
        return cleaned


class RefreshRequest(BaseModel):
    refresh: str


class LogoutRequest(BaseModel):
    refresh: str


class ProfileUpdateRequest(BaseModel):
    avatar_url: str | None = None
    description: str | None = None


class PhoneChangeRequest(BaseModel):
    new_phone: str = Field(min_length=5, max_length=20)

    @field_validator("new_phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned.lstrip('+')}"
        return cleaned


class PhoneChangeConfirmRequest(BaseModel):
    new_phone: str
    code: str

    @field_validator("new_phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned.lstrip('+')}"
        return cleaned


class RoleUpdateRequest(BaseModel):
    role: str = Field(pattern="^(ORGANIZER|USER)$")
