from uuid import UUID

from django.shortcuts import get_object_or_404
from pydantic import ValidationError as PydanticValidationError
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from shared.django_utils import blacklist_refresh_token, get_tokens_for_user
from shared.permissions import IsInternalService
from users.models import User, UserRole
from users.permissions import IsSuperAdmin
from users.schemas import (
    LoginRequest,
    LogoutRequest,
    PhoneChangeConfirmRequest,
    PhoneChangeRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    RoleUpdateRequest,
    VerifyOTPRequest,
)
from users.serializers import BulkUsersRequestSerializer, UserPublicSerializer, UserSerializer
from users.services import RegistrationStore


def pydantic_error_response(exc: PydanticValidationError) -> Response:
    return Response({"detail": exc.errors()}, status=status.HTTP_400_BAD_REQUEST)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            payload = RegisterRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        if User.objects.filter(phone=payload.phone).exists():
            return Response({"detail": "User with this phone already exists."}, status=status.HTTP_400_BAD_REQUEST)

        store = RegistrationStore()
        store.start_registration(payload.phone, payload.password)
        return Response(
            {"detail": "OTP sent. Check server logs in development.", "phone": payload.phone},
            status=status.HTTP_201_CREATED,
        )


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            payload = VerifyOTPRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        if User.objects.filter(phone=payload.phone).exists():
            return Response({"detail": "User already registered."}, status=status.HTTP_400_BAD_REQUEST)

        store = RegistrationStore()
        password_hash = store.complete_registration(payload.phone, payload.code)
        if not password_hash:
            return Response({"detail": "Invalid or expired OTP."}, status=status.HTTP_400_BAD_REQUEST)

        user = User(
            phone=payload.phone,
            role=UserRole.USER,
            is_verified=True,
        )
        user.password = password_hash
        user.save()
        tokens = get_tokens_for_user(user)
        return Response({**tokens, "user": UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            payload = LoginRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        user = User.objects.filter(phone=payload.phone, is_active=True).first()
        if not user or not user.check_password(payload.password):
            return Response({"detail": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_verified:
            return Response({"detail": "Phone not verified."}, status=status.HTTP_403_FORBIDDEN)

        tokens = get_tokens_for_user(user)
        return Response({**tokens, "user": UserSerializer(user).data})


class RefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            payload = RefreshRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        from rest_framework_simplejwt.serializers import TokenRefreshSerializer

        serializer = TokenRefreshSerializer(data={"refresh": payload.refresh})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            payload = LogoutRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        blacklist_refresh_token(payload.refresh)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        try:
            payload = ProfileUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        user = request.user
        if payload.avatar_url is not None:
            user.avatar_url = payload.avatar_url
        if payload.description is not None:
            user.description = payload.description
        user.save(update_fields=["avatar_url", "description", "updated_at"])
        return Response(UserSerializer(user).data)


class PhoneChangeStartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            payload = PhoneChangeRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        if User.objects.filter(phone=payload.new_phone).exclude(id=request.user.id).exists():
            return Response({"detail": "Phone already in use."}, status=status.HTTP_400_BAD_REQUEST)

        store = RegistrationStore()
        store.start_phone_change(str(request.user.id), payload.new_phone)
        return Response({"detail": "OTP sent to new phone. Check server logs in development."})


class PhoneChangeConfirmView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            payload = PhoneChangeConfirmRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        store = RegistrationStore()
        if not store.verify_phone_change(payload.new_phone, payload.code):
            return Response({"detail": "Invalid or expired OTP."}, status=status.HTTP_400_BAD_REQUEST)

        pending = store.get_pending_phone(str(request.user.id))
        if pending != payload.new_phone:
            return Response({"detail": "Phone change session expired."}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        user.phone = payload.new_phone
        user.save(update_fields=["phone", "updated_at"])
        store.clear_pending_phone(str(request.user.id))
        return Response(UserSerializer(user).data)


class UserRoleUpdateView(APIView):
    permission_classes = [IsSuperAdmin]

    def patch(self, request, user_id: UUID):
        try:
            payload = RoleUpdateRequest.model_validate(request.data)
        except PydanticValidationError as exc:
            return pydantic_error_response(exc)

        user = get_object_or_404(User, id=user_id)
        if user.role == UserRole.SUPERADMIN:
            return Response({"detail": "Cannot change superadmin role."}, status=status.HTTP_400_BAD_REQUEST)

        user.role = payload.role
        user.save(update_fields=["role", "updated_at"])
        return Response(UserSerializer(user).data)


class InternalUserDetailView(APIView):
    permission_classes = [IsInternalService]

    def get(self, request, user_id: UUID):
        user = get_object_or_404(User, id=user_id, is_active=True)
        return Response(UserPublicSerializer(user).data)


class InternalUsersBulkView(APIView):
    permission_classes = [IsInternalService]

    def post(self, request):
        serializer = BulkUsersRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        users = User.objects.filter(id__in=serializer.validated_data["user_ids"], is_active=True)
        return Response(UserPublicSerializer(users, many=True).data)
