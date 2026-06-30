import json

import redis
from django.contrib.auth.hashers import make_password

from shared.config import REDIS_URL
from shared.otp import OTPService


class RegistrationStore:
    """Temporary storage for pending registrations before OTP verification."""

    def __init__(self):
        self._client = redis.from_url(REDIS_URL, decode_responses=True)
        self._otp = OTPService()

    def _key(self, phone: str) -> str:
        return f"pending_registration:{phone}"

    def start_registration(self, phone: str, password: str) -> str:
        payload = json.dumps({"password": make_password(password)})
        self._client.setex(self._key(phone), 600, payload)
        return self._otp.create(phone, "register")

    def complete_registration(self, phone: str, code: str) -> str | None:
        if not self._otp.verify(phone, "register", code):
            return None
        raw = self._client.get(self._key(phone))
        if not raw:
            return None
        self._client.delete(self._key(phone))
        data = json.loads(raw)
        return data["password"]

    def start_phone_change(self, user_id: str, phone: str) -> str:
        self._client.setex(f"pending_phone:{user_id}", 600, phone)
        return self._otp.create(phone, "phone_change")

    def get_pending_phone(self, user_id: str) -> str | None:
        return self._client.get(f"pending_phone:{user_id}")

    def clear_pending_phone(self, user_id: str) -> None:
        self._client.delete(f"pending_phone:{user_id}")

    def verify_phone_change(self, phone: str, code: str) -> bool:
        return self._otp.verify(phone, "phone_change", code)
