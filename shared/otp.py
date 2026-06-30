import logging
import random
import string

import redis

from shared.config import OTP_CHEAT_CODE, OTP_TTL_SECONDS, REDIS_URL

logger = logging.getLogger(__name__)


class OTPService:
    def __init__(self, redis_url: str = REDIS_URL):
        self._client = redis.from_url(redis_url, decode_responses=True)

    @staticmethod
    def _generate_code(length: int = 6) -> str:
        return "".join(random.choices(string.digits, k=length))

    def _key(self, phone: str, purpose: str) -> str:
        return f"otp:{purpose}:{phone}"

    def create(self, phone: str, purpose: str) -> str:
        code = self._generate_code()
        self._client.setex(self._key(phone, purpose), OTP_TTL_SECONDS, code)
        logger.info("OTP for %s (%s): %s", phone, purpose, code)
        return code

    def verify(self, phone: str, purpose: str, code: str) -> bool:
        if OTP_CHEAT_CODE and code == OTP_CHEAT_CODE:
            logger.info("OTP cheat code accepted for %s (%s)", phone, purpose)
            return True
        stored = self._client.get(self._key(phone, purpose))
        if stored and stored == code:
            self._client.delete(self._key(phone, purpose))
            return True
        return False

    def delete(self, phone: str, purpose: str) -> None:
        self._client.delete(self._key(phone, purpose))
