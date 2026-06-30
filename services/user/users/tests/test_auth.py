import pytest
from rest_framework.test import APIClient

from users.models import User, UserRole


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    """Use in-memory Redis so tests run without Docker."""
    import fakeredis

    server = fakeredis.FakeServer()
    client = fakeredis.FakeRedis(server=server, decode_responses=True)

    def _from_url(url, decode_responses=True):
        return client

    monkeypatch.setattr("redis.from_url", _from_url)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def verified_user(db):
    user = User.objects.create_user(phone="+79991112233", password="Password123!")
    user.is_verified = True
    user.save()
    return user


@pytest.mark.django_db
def test_register_and_verify_with_cheat_code(api_client, settings, monkeypatch):
    monkeypatch.setenv("OTP_CHEAT_CODE", "000000")

    response = api_client.post(
        "/api/auth/register/",
        {"phone": "+79992223344", "password": "Password123!"},
        format="json",
    )
    assert response.status_code == 201

    response = api_client.post(
        "/api/auth/verify-otp/",
        {"phone": "+79992223344", "code": "000000"},
        format="json",
    )
    assert response.status_code == 201
    assert "access" in response.data
    assert response.data["user"]["role"] == UserRole.USER


@pytest.mark.django_db
def test_login(api_client, verified_user):
    response = api_client.post(
        "/api/auth/login/",
        {"phone": verified_user.phone, "password": "Password123!"},
        format="json",
    )
    assert response.status_code == 200
    assert "access" in response.data
