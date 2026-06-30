from pydantic import BaseModel, Field


class WishlistCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = ""


class WishlistUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None


class WishlistItemCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    link: str = ""
    description: str = ""
    estimated_price: float | None = None


class WishlistItemUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    link: str | None = None
    description: str | None = None
    estimated_price: float | None = None
