from uuid import UUID

from django.shortcuts import get_object_or_404
from pydantic import ValidationError as PydanticValidationError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from shared.clients import EventsServiceClient
from chat_app.models import ChatMessage, ChatRoom, MessageSenderRole
from chat_app.schemas import SendMessageRequest
from chat_app.serializers import ChatMessageSerializer, ChatRoomSerializer


def pydantic_error_response(exc: PydanticValidationError) -> Response:
    return Response({"detail": exc.errors()}, status=status.HTTP_400_BAD_REQUEST)


def resolve_user_role(event_id: UUID, user_id: UUID) -> tuple[str, UUID, UUID] | None:
    """Return (role, santa_id, recipient_id) for chat pair."""
    assignment = EventsServiceClient().get_assignment(event_id, user_id)
    if not assignment:
        return None

    santa_id = UUID(assignment["santa_user_id"])
    recipient_id = UUID(assignment["recipient_user_id"])

    if str(user_id) == str(santa_id):
        return MessageSenderRole.SANTA, santa_id, recipient_id
    if str(user_id) == str(recipient_id):
        return MessageSenderRole.RECIPIENT, santa_id, recipient_id
    return None


def ensure_active_event(event_id: UUID) -> tuple[bool, Response | None]:
    event = EventsServiceClient().get_event_status(event_id)
    if not event:
        return False, Response({"detail": "Event not found."}, status=404)
    if event.get("status") != "ACTIVE":
        return False, Response({"detail": "Chat available only for ACTIVE events."}, status=400)
    if not event.get("draw_completed"):
        return False, Response({"detail": "Draw must be completed before chat."}, status=400)
    return True, None


class EventChatView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, event_id: UUID):
        if request.user.is_superadmin:
            rooms = ChatRoom.objects.filter(event_id=event_id).prefetch_related("messages")
            return Response(ChatRoomSerializer(rooms, many=True).data)

        ok, error = ensure_active_event(event_id)
        if not ok:
            return error

        resolved = resolve_user_role(event_id, request.user.id)
        if not resolved:
            return Response({"detail": "You are not part of a Santa pair in this event."}, status=403)

        _, santa_id, recipient_id = resolved
        room, _ = ChatRoom.objects.get_or_create(
            event_id=event_id,
            santa_user_id=santa_id,
            defaults={"recipient_user_id": recipient_id},
        )
        return Response(ChatRoomSerializer(room).data)


class ChatMessagesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, room_id: UUID):
        room = get_object_or_404(ChatRoom.objects.prefetch_related("messages"), id=room_id)
        if not self._has_access(request, room):
            return Response({"detail": "Forbidden."}, status=403)
        return Response(ChatMessageSerializer(room.messages.all(), many=True).data)

    def post(self, request, room_id: UUID):
        room = get_object_or_404(ChatRoom, id=room_id)
        if not self._has_access(request, room):
            return Response({"detail": "Forbidden."}, status=403)

        ok, error = ensure_active_event(room.event_id)
        if not ok:
            return error

        try:
            payload = SendMessageRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        resolved = resolve_user_role(room.event_id, request.user.id)
        if not resolved:
            return Response({"detail": "Forbidden."}, status=403)

        role, _, _ = resolved
        message = ChatMessage.objects.create(
            room=room,
            sender_user_id=request.user.id,
            sender_role=role,
            text=payload.text,
        )
        return Response(ChatMessageSerializer(message).data, status=status.HTTP_201_CREATED)

    def _has_access(self, request, room: ChatRoom) -> bool:
        if request.user.is_superadmin:
            return True
        return str(request.user.id) in {str(room.santa_user_id), str(room.recipient_user_id)}
