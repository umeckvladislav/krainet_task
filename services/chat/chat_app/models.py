import uuid

from django.db import models


class ChatRoom(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_id = models.UUIDField(db_index=True)
    santa_user_id = models.UUIDField(db_index=True)
    recipient_user_id = models.UUIDField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "chat_rooms"
        unique_together = [("event_id", "santa_user_id")]

    def __str__(self) -> str:
        return f"Chat {self.event_id}"


class MessageSenderRole(models.TextChoices):
    SANTA = "SANTA", "Санта"
    RECIPIENT = "RECIPIENT", "Подопечный"


class ChatMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, related_name="messages", on_delete=models.CASCADE)
    sender_user_id = models.UUIDField()
    sender_role = models.CharField(max_length=20, choices=MessageSenderRole.choices)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "chat_messages"
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.sender_role}: {self.text[:30]}"
