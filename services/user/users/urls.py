from django.urls import re_path

from users.views import (
    InternalUserDetailView,
    InternalUsersBulkView,
    LoginView,
    LogoutView,
    PhoneChangeConfirmView,
    PhoneChangeStartView,
    ProfileView,
    RefreshView,
    RegisterView,
    UserRoleUpdateView,
    VerifyOTPView,
)

urlpatterns = [
    re_path(r"^auth/register/?$", RegisterView.as_view(), name="register"),
    re_path(r"^auth/verify-otp/?$", VerifyOTPView.as_view(), name="verify-otp"),
    re_path(r"^auth/login/?$", LoginView.as_view(), name="login"),
    re_path(r"^auth/refresh/?$", RefreshView.as_view(), name="refresh"),
    re_path(r"^auth/logout/?$", LogoutView.as_view(), name="logout"),
    re_path(r"^profile/?$", ProfileView.as_view(), name="profile"),
    re_path(r"^profile/phone/?$", PhoneChangeStartView.as_view(), name="phone-change-start"),
    re_path(r"^profile/phone/confirm/?$", PhoneChangeConfirmView.as_view(), name="phone-change-confirm"),
    re_path(
        r"^admin/users/(?P<user_id>[0-9a-f-]{36})/role/?$",
        UserRoleUpdateView.as_view(),
        name="user-role-update",
    ),
    re_path(
        r"^internal/users/(?P<user_id>[0-9a-f-]{36})/?$",
        InternalUserDetailView.as_view(),
        name="internal-user-detail",
    ),
    re_path(r"^internal/users/bulk/?$", InternalUsersBulkView.as_view(), name="internal-users-bulk"),
]
