from uuid import UUID

import httpx
from pydantic import BaseModel, Field

from shared.config import SERVICE_INTERNAL_TOKEN, USER_SERVICE_URL, WISHLIST_SERVICE_URL, EVENTS_SERVICE_URL


class UserPublicSchema(BaseModel):
    id: UUID
    phone: str
    role: str
    avatar_url: str = ""
    description: str = ""


class WishlistItemSchema(BaseModel):
    id: UUID
    title: str
    link: str = ""
    description: str = ""
    estimated_price: str | None = None


class WishlistSchema(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    description: str = ""
    is_primary: bool = False
    items: list[WishlistItemSchema] = Field(default_factory=list)


class ServiceClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self._headers = {"X-Service-Token": SERVICE_INTERNAL_TOKEN}

    def _get(self, path: str, params: dict | None = None) -> dict | list:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                f"{self.base_url}{path}",
                headers=self._headers,
                params=params or {},
            )
            response.raise_for_status()
            return response.json()

    def _post(self, path: str, json: dict | None = None) -> dict | list:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(
                f"{self.base_url}{path}",
                headers=self._headers,
                json=json or {},
            )
            response.raise_for_status()
            return response.json()


class UserServiceClient(ServiceClient):
    def __init__(self):
        super().__init__(USER_SERVICE_URL)

    def get_user(self, user_id: UUID) -> UserPublicSchema | None:
        try:
            data = self._get(f"/api/internal/users/{user_id}/")
            return UserPublicSchema.model_validate(data)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            raise

    def user_exists(self, user_id: UUID) -> bool:
        return self.get_user(user_id) is not None

    def get_users_bulk(self, user_ids: list[UUID]) -> list[UserPublicSchema]:
        if not user_ids:
            return []
        data = self._post(
            "/api/internal/users/bulk/",
            json={"user_ids": [str(uid) for uid in user_ids]},
        )
        return [UserPublicSchema.model_validate(item) for item in data]


class EventsServiceClient(ServiceClient):
    def __init__(self):
        super().__init__(EVENTS_SERVICE_URL)

    def get_event_status(self, event_id: UUID) -> dict | None:
        try:
            return self._get(f"/api/internal/{event_id}/")
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            raise

    def get_assignment(self, event_id: UUID, user_id: UUID) -> dict | None:
        try:
            return self._get(f"/api/internal/{event_id}/assignments/{user_id}/")
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            raise


class WishlistServiceClient(ServiceClient):
    def __init__(self):
        super().__init__(WISHLIST_SERVICE_URL)

    def get_wishlist(self, wishlist_id: UUID, user_id: UUID | None = None) -> WishlistSchema | None:
        try:
            params = {"user_id": str(user_id)} if user_id else None
            data = self._get(f"/api/internal/{wishlist_id}/", params=params)
            return WishlistSchema.model_validate(data)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            raise

    def wishlist_belongs_to_user(self, wishlist_id: UUID, user_id: UUID) -> bool:
        wishlist = self.get_wishlist(wishlist_id, user_id=user_id)
        return wishlist is not None and wishlist.user_id == user_id
