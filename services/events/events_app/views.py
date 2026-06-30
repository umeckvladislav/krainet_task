from uuid import UUID

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from pydantic import ValidationError as PydanticValidationError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from shared.clients import UserServiceClient, WishlistServiceClient
from events_app.draw import DrawError, compute_secret_santa_assignments
from events_app.models import Event, EventAssignment, EventParticipant, EventStatus
from events_app.permissions import IsOrganizerOrSuperAdmin, can_join_event
from events_app.schemas import AddParticipantsRequest, EventCreateRequest, EventUpdateRequest, ParticipationUpdateRequest
from events_app.serializers import EventListSerializer, EventSerializer
from shared.permissions import IsInternalService


def pydantic_error_response(exc: PydanticValidationError) -> Response:
    return Response({"detail": exc.errors()}, status=status.HTTP_400_BAD_REQUEST)


class EventListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        category = request.query_params.get("category", "active")
        now = timezone.now()
        queryset = Event.objects.prefetch_related("participants")

        if category == "active":
            queryset = queryset.filter(status__in=[EventStatus.CREATED, EventStatus.ACTIVE])
        elif category == "past":
            queryset = queryset.filter(status=EventStatus.COMPLETED)
        elif category == "archived":
            queryset = queryset.filter(status=EventStatus.ARCHIVED)
        else:
            return Response({"detail": "Invalid category. Use active|past|archived."}, status=400)

        serializer = EventListSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        if not request.user.is_organizer:
            return Response({"detail": "Only organizers can create events."}, status=status.HTTP_403_FORBIDDEN)

        try:
            payload = EventCreateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        event = Event.objects.create(
            organizer_id=request.user.id,
            title=payload.title,
            description=payload.description,
            min_gift_amount=payload.min_gift_amount,
            max_gift_amount=payload.max_gift_amount,
            start_date=payload.start_date,
            end_date=payload.end_date,
            registration_deadline=payload.registration_deadline,
        )
        return Response(EventSerializer(event).data, status=status.HTTP_201_CREATED)


class EventDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, event_id: UUID):
        event = get_object_or_404(Event.objects.prefetch_related("participants"), id=event_id)
        return Response(EventSerializer(event).data)

    def patch(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        if event.status != EventStatus.CREATED:
            return Response({"detail": "Can only edit events in CREATED status."}, status=400)

        try:
            payload = EventUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        for field in ["title", "description", "min_gift_amount", "max_gift_amount", "start_date", "end_date", "registration_deadline"]:
            value = getattr(payload, field)
            if value is not None:
                setattr(event, field, value)
        event.save()
        return Response(EventSerializer(event).data)


class EventStartView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizerOrSuperAdmin]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=403)
        if event.status != EventStatus.CREATED:
            return Response({"detail": "Event must be in CREATED status."}, status=400)
        if event.participants.count() < 2:
            return Response({"detail": "At least 2 participants required."}, status=400)

        event.status = EventStatus.ACTIVE
        event.save(update_fields=["status", "updated_at"])
        return Response(EventSerializer(event).data)


class EventCompleteView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizerOrSuperAdmin]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=403)
        if event.status != EventStatus.ACTIVE:
            return Response({"detail": "Event must be ACTIVE."}, status=400)

        event.status = EventStatus.COMPLETED
        event.save(update_fields=["status", "updated_at"])
        return Response(EventSerializer(event).data)


class EventArchiveView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizerOrSuperAdmin]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=403)
        if event.status != EventStatus.COMPLETED:
            return Response({"detail": "Event must be COMPLETED."}, status=400)

        event.status = EventStatus.ARCHIVED
        event.save(update_fields=["status", "updated_at"])
        return Response(EventSerializer(event).data)


class EventAddParticipantsView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizerOrSuperAdmin]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=403)

        try:
            payload = AddParticipantsRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        user_client = UserServiceClient()
        created = []
        for raw_id in payload.user_ids:
            user_id = UUID(raw_id)
            if not user_client.user_exists(user_id):
                return Response({"detail": f"User {user_id} not found."}, status=400)
            participant, was_created = EventParticipant.objects.get_or_create(event=event, user_id=user_id)
            if was_created:
                created.append(str(participant.user_id))

        return Response({"added": created, "event": EventSerializer(event).data})


class EventJoinView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not can_join_event(event):
            return Response({"detail": "Registration closed or event unavailable."}, status=400)

        participant, created = EventParticipant.objects.get_or_create(event=event, user_id=request.user.id)
        if not created:
            return Response({"detail": "Already joined."}, status=400)

        from events_app.serializers import EventParticipantSerializer

        return Response(EventParticipantSerializer(participant).data, status=status.HTTP_201_CREATED)


class EventParticipationView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        participant = get_object_or_404(EventParticipant, event=event, user_id=request.user.id)

        try:
            payload = ParticipationUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        if payload.wishlist_id is not None:
            wishlist_id = UUID(payload.wishlist_id)
            if not WishlistServiceClient().wishlist_belongs_to_user(wishlist_id, request.user.id):
                return Response({"detail": "Wishlist not found."}, status=400)
            participant.wishlist_id = wishlist_id

        if payload.gift_sent is not None:
            if event.status != EventStatus.ACTIVE:
                return Response({"detail": "Gift status can only be changed during ACTIVE event."}, status=400)
            participant.gift_sent = payload.gift_sent

        participant.save()
        from events_app.serializers import EventParticipantSerializer

        return Response(EventParticipantSerializer(participant).data)


class EventDrawView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizerOrSuperAdmin]

    def post(self, request, event_id: UUID):
        event = get_object_or_404(Event.objects.prefetch_related("participants"), id=event_id)
        if not (request.user.is_superadmin or str(event.organizer_id) == str(request.user.id)):
            return Response({"detail": "Forbidden."}, status=403)
        if event.draw_completed:
            return Response({"detail": "Draw already completed."}, status=400)

        now = timezone.now()
        manual_allowed = event.status in {EventStatus.CREATED, EventStatus.ACTIVE}
        deadline_passed = now >= event.registration_deadline
        if not manual_allowed and not deadline_passed:
            return Response({"detail": "Draw not allowed yet."}, status=400)

        participant_ids = list(event.participants.values_list("user_id", flat=True))
        try:
            mapping = compute_secret_santa_assignments(participant_ids)
        except DrawError as exc:
            return Response({"detail": str(exc)}, status=400)

        with transaction.atomic():
            EventAssignment.objects.filter(event=event).delete()
            EventAssignment.objects.bulk_create(
                [
                    EventAssignment(
                        event=event,
                        santa_user_id=santa_id,
                        recipient_user_id=recipient_id,
                    )
                    for santa_id, recipient_id in mapping.items()
                ]
            )
            event.draw_completed = True
            if event.status == EventStatus.CREATED:
                event.status = EventStatus.ACTIVE
            event.save(update_fields=["draw_completed", "status", "updated_at"])

        return Response({"detail": "Draw completed.", "participants": len(participant_ids)})


class MyAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        if not event.draw_completed:
            return Response({"detail": "Draw not completed yet."}, status=400)

        assignment = EventAssignment.objects.filter(event=event, santa_user_id=request.user.id).first()
        if not assignment:
            return Response({"detail": "You are not a participant."}, status=404)

        user_client = UserServiceClient()
        wishlist_client = WishlistServiceClient()

        recipient = user_client.get_user(assignment.recipient_user_id)
        participant = EventParticipant.objects.filter(event=event, user_id=assignment.recipient_user_id).first()
        wishlist = None
        if participant and participant.wishlist_id:
            wishlist = wishlist_client.get_wishlist(participant.wishlist_id)

        return Response(
            {
                "event_id": str(event.id),
                "recipient": recipient.model_dump(mode="json") if recipient else {"id": str(assignment.recipient_user_id)},
                "wishlist": wishlist.model_dump(mode="json") if wishlist else None,
            }
        )


class InternalAssignmentView(APIView):
    permission_classes = [IsInternalService]

    def get(self, request, event_id: UUID, user_id: UUID):
        assignment = EventAssignment.objects.filter(event_id=event_id, santa_user_id=user_id).first()
        if not assignment:
            reverse = EventAssignment.objects.filter(event_id=event_id, recipient_user_id=user_id).first()
            if not reverse:
                return Response({"detail": "No assignment."}, status=404)
            return Response(
                {
                    "santa_user_id": str(reverse.santa_user_id),
                    "recipient_user_id": str(reverse.recipient_user_id),
                    "role": "RECIPIENT",
                }
            )
        return Response(
            {
                "santa_user_id": str(assignment.santa_user_id),
                "recipient_user_id": str(assignment.recipient_user_id),
                "role": "SANTA",
            }
        )


class InternalEventStatusView(APIView):
    permission_classes = [IsInternalService]

    def get(self, request, event_id: UUID):
        event = get_object_or_404(Event, id=event_id)
        return Response({"id": str(event.id), "status": event.status, "draw_completed": event.draw_completed})
