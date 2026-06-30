from rest_framework.permissions import BasePermission

from users.models import UserRole


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == UserRole.SUPERADMIN
        )


class IsOrganizerOrAbove(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in {UserRole.SUPERADMIN, UserRole.ORGANIZER}
        )
