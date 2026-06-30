from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class EventCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = ""
    min_gift_amount: float = Field(ge=0)
    max_gift_amount: float = Field(ge=0)
    start_date: datetime
    end_date: datetime
    registration_deadline: datetime

    @model_validator(mode="after")
    def validate_dates(self):
        if self.min_gift_amount > self.max_gift_amount:
            raise ValueError("min_gift_amount cannot exceed max_gift_amount")
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date")
        if self.registration_deadline > self.end_date:
            raise ValueError("registration_deadline must be before or equal to end_date")
        return self


class EventUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    min_gift_amount: float | None = Field(default=None, ge=0)
    max_gift_amount: float | None = Field(default=None, ge=0)
    start_date: datetime | None = None
    end_date: datetime | None = None
    registration_deadline: datetime | None = None


class AddParticipantsRequest(BaseModel):
    user_ids: list[str] = Field(min_length=1)


class ParticipationUpdateRequest(BaseModel):
    wishlist_id: str | None = None
    gift_sent: bool | None = None
