from rest_framework.permissions import BasePermission

from shared.config import SERVICE_INTERNAL_TOKEN


class IsInternalService(BasePermission):
    """Allow requests from other microservices via shared token."""

    def has_permission(self, request, view) -> bool:
        token = request.headers.get("X-Service-Token", "")
        return token == SERVICE_INTERNAL_TOKEN
