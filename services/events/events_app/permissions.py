from rest_framework.permissions import BasePermission

from events_app.models import Event, EventStatus


class IsOrganizerOrSuperAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated and request.user.is_organizer)


class IsEventOrganizer(BasePermission):
    def has_object_permission(self, request, view, obj: Event) -> bool:
        if request.user.is_superadmin:
            return True
        return str(obj.organizer_id) == str(request.user.id)


def can_join_event(event: Event) -> bool:
    from django.utils import timezone

    now = timezone.now()
    return event.status in {EventStatus.CREATED, EventStatus.ACTIVE} and now <= event.registration_deadline
