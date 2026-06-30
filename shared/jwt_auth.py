from dataclasses import dataclass
from uuid import UUID

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken


@dataclass
class JWTUser:
    id: UUID
    role: str = "USER"

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def pk(self):
        return self.id

    @property
    def is_superadmin(self) -> bool:
        return self.role == "SUPERADMIN"

    @property
    def is_organizer(self) -> bool:
        return self.role in {"SUPERADMIN", "ORGANIZER"}


class JWTUserAuthentication(JWTAuthentication):
    """Validate JWT and expose user_id/role without local User model."""

    def get_user(self, validated_token):
        try:
            user_id = validated_token["user_id"]
            role = validated_token.get("role", "USER")
        except KeyError as exc:
            raise InvalidToken("Token contained no recognizable user identification") from exc
        return JWTUser(id=UUID(str(user_id)), role=role)
