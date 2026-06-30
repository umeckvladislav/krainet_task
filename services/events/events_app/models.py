import uuid

from django.db import models


class EventStatus(models.TextChoices):
    CREATED = "CREATED", "Создано"
    ACTIVE = "ACTIVE", "Активно"
    COMPLETED = "COMPLETED", "Завершено"
    ARCHIVED = "ARCHIVED", "Архивировано"


class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organizer_id = models.UUIDField(db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    min_gift_amount = models.DecimalField(max_digits=12, decimal_places=2)
    max_gift_amount = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    registration_deadline = models.DateTimeField()
    status = models.CharField(max_length=20, choices=EventStatus.choices, default=EventStatus.CREATED)
    draw_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "events"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class EventParticipant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(Event, related_name="participants", on_delete=models.CASCADE)
    user_id = models.UUIDField(db_index=True)
    wishlist_id = models.UUIDField(null=True, blank=True)
    gift_sent = models.BooleanField(default=False)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "event_participants"
        unique_together = [("event", "user_id")]

    def __str__(self) -> str:
        return f"{self.user_id} @ {self.event_id}"


class EventAssignment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(Event, related_name="assignments", on_delete=models.CASCADE)
    santa_user_id = models.UUIDField(db_index=True)
    recipient_user_id = models.UUIDField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "event_assignments"
        unique_together = [
            ("event", "santa_user_id"),
            ("event", "recipient_user_id"),
        ]

    def __str__(self) -> str:
        return f"{self.santa_user_id} -> {self.recipient_user_id}"
