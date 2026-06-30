"""
Полный интеграционный тест API (нужен запущенный docker compose).

Запуск:
  cd secret_santa
  docker compose up --build -d
  py -3 scripts/test_api_integration.py
"""

from __future__ import annotations

import sys
import time
from datetime import datetime, timedelta, timezone

import httpx

BASE = "http://localhost:8080"
SUPERADMIN_PHONE = "+79990000000"
SUPERADMIN_PASSWORD = "SuperAdmin123!"
OTP_CODE = "000000"


class TestFailure(Exception):
    pass


def check(name: str, condition: bool, detail: str = "") -> None:
    if not condition:
        raise TestFailure(f"FAIL: {name}" + (f" — {detail}" if detail else ""))
    print(f"  OK  {name}")


def wait_for_api(timeout: int = 180) -> None:
    print(f"Ожидание API на {BASE} (до {timeout}s)...")
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with httpx.Client(timeout=3.0) as client:
                r = client.get(f"{BASE}/health")
                if r.status_code == 200:
                    print("API доступен")
                    return
        except httpx.HTTPError:
            pass
        time.sleep(3)
    raise TestFailure("API не ответил. Запусти: docker compose up --build")


def main() -> int:
    print("=== Secret Santa API integration test ===\n")
    wait_for_api()

    suffix = str(int(time.time()))[-7:]
    org_phone = f"+7999{suffix}1"
    user_phone = f"+7999{suffix}2"

    with httpx.Client(base_url=BASE, timeout=30.0) as client:
        # 1. Superadmin login
        r = client.post(
            "/api/users/auth/login/",
            json={"phone": SUPERADMIN_PHONE, "password": SUPERADMIN_PASSWORD},
        )
        check("superadmin login", r.status_code == 200, r.text)
        admin_token = r.json()["access"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}

        # 2. Register organizer
        r = client.post(
            "/api/users/auth/register/",
            json={"phone": org_phone, "password": "Password123!"},
        )
        check("organizer register", r.status_code == 201, r.text)
        r = client.post(
            "/api/users/auth/verify-otp/",
            json={"phone": org_phone, "code": OTP_CODE},
        )
        check("organizer verify otp", r.status_code == 201, r.text)
        org_user_id = r.json()["user"]["id"]
        org_token = r.json()["access"]

        # 3. Promote to ORGANIZER
        r = client.patch(
            f"/api/users/admin/users/{org_user_id}/role/",
            headers=admin_headers,
            json={"role": "ORGANIZER"},
        )
        check("promote organizer", r.status_code == 200, r.text)

        # Re-login to refresh JWT role claim
        r = client.post(
            "/api/users/auth/login/",
            json={"phone": org_phone, "password": "Password123!"},
        )
        check("organizer re-login", r.status_code == 200, r.text)
        org_token = r.json()["access"]
        org_headers = {"Authorization": f"Bearer {org_token}"}

        # 4. Register participant
        r = client.post(
            "/api/users/auth/register/",
            json={"phone": user_phone, "password": "Password123!"},
        )
        check("user register", r.status_code == 201, r.text)
        r = client.post(
            "/api/users/auth/verify-otp/",
            json={"phone": user_phone, "code": OTP_CODE},
        )
        check("user verify otp", r.status_code == 201, r.text)
        user_id = r.json()["user"]["id"]
        user_token = r.json()["access"]
        user_headers = {"Authorization": f"Bearer {user_token}"}

        # 5. Wishlist
        r = client.post(
            "/api/wishlists/",
            headers=org_headers,
            json={"title": "Мои желания", "description": "Тест"},
        )
        check("create wishlist", r.status_code == 201, r.text)
        wishlist_id = r.json()["id"]

        r = client.post(
            f"/api/wishlists/{wishlist_id}/items/",
            headers=org_headers,
            json={"title": "Книга", "estimated_price": 1500},
        )
        check("add wishlist item", r.status_code == 201, r.text)

        # 6. Create event
        now = datetime.now(timezone.utc)
        r = client.post(
            "/api/events/",
            headers=org_headers,
            json={
                "title": "Тестовый Тайный Санта",
                "description": "Integration test",
                "min_gift_amount": 500,
                "max_gift_amount": 3000,
                "start_date": now.isoformat().replace("+00:00", "Z"),
                "end_date": (now + timedelta(days=30)).isoformat().replace("+00:00", "Z"),
                "registration_deadline": (now + timedelta(days=14)).isoformat().replace("+00:00", "Z"),
            },
        )
        check("create event", r.status_code == 201, r.text)
        event_id = r.json()["id"]

        # 7. Add participants
        r = client.post(
            f"/api/events/{event_id}/participants/",
            headers=org_headers,
            json={"user_ids": [org_user_id, user_id]},
        )
        check("add participants", r.status_code == 200, r.text)

        # 8. Participation wishlist
        r = client.patch(
            f"/api/events/{event_id}/participation/",
            headers=org_headers,
            json={"wishlist_id": wishlist_id},
        )
        check("set wishlist for event", r.status_code == 200, r.text)

        # 9. Start + draw
        r = client.post(f"/api/events/{event_id}/start/", headers=org_headers)
        check("start event", r.status_code == 200, r.text)

        r = client.post(f"/api/events/{event_id}/draw/", headers=org_headers)
        check("draw", r.status_code == 200, r.text)

        # 10. Assignment
        r = client.get(f"/api/events/{event_id}/my-assignment/", headers=org_headers)
        check("my assignment", r.status_code == 200, r.text)

        # 11. Chat room
        r = client.get(f"/api/chat/events/{event_id}/room/", headers=org_headers)
        check("chat room", r.status_code == 200, r.text)
        room_id = r.json()["id"]

        r = client.post(
            f"/api/chat/rooms/{room_id}/messages/",
            headers=org_headers,
            json={"text": "Привет от Санты!"},
        )
        check("send chat message", r.status_code == 201, r.text)

        # 12. List events
        r = client.get("/api/events/?category=active", headers=user_headers)
        check("list active events", r.status_code == 200, r.text)

    print("\n=== ALL INTEGRATION TESTS PASSED ===")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except TestFailure as exc:
        print(f"\n{exc}")
        raise SystemExit(1) from exc
    except httpx.HTTPError as exc:
        print(f"\nHTTP error: {exc}")
        raise SystemExit(1) from exc
