# Разбор проекта «Тайный Санта»

Подробное объяснение **этого** репозитория: что где лежит, как течёт запрос, что делает каждый сервис.

> Не понимаешь термин? Смотри [BACKEND_BASICS.md](BACKEND_BASICS.md).

---

## Содержание

1. [Бизнес-логика приложения](#1-бизнес-логика-приложения)
2. [Общая схема](#2-общая-схема)
3. [Папка shared](#3-папка-shared)
4. [Сервис User](#4-сервис-user)
5. [Сервис Wishlist](#5-сервис-wishlist)
6. [Сервис Events](#6-сервис-events)
7. [Сервис Chat](#7-сервис-chat)
8. [Nginx и Docker](#8-nginx-и-docker)
9. [Файл .env](#9-файл-env)
10. [Как читать код](#10-как-читать-код)
11. [Пошаговый сценарий руками](#11-пошаговый-сценарий-руками)

---

## 1. Бизнес-логика приложения

### Роли

| Роль | Кто это | Что может |
|------|---------|-----------|
| **SUPERADMIN** | Админ системы (1 шт., создаётся при старте) | Всё + назначать ORGANIZER |
| **ORGANIZER** | Организатор игры | Создавать/вести мероприятия |
| **USER** | Обычный участник | Wishlist, участие в играх |

### Жизненный цикл мероприятия

```
CREATED     →  набор участников, можно редактировать
    ↓ start (или draw)
ACTIVE      →  игра идёт, жеребьёвка, чат, gift_sent
    ↓ complete
COMPLETED   →  мероприятие закончилось
    ↓ archive
ARCHIVED    →  в архиве
```

### Жеребьёвка (Secret Santa)

Каждый участник дарит **одному** человеку и **не дарит себе**.  
Это математически называется **derangement** (перестановка без неподвижных точек).

Файл алгоритма: `services/events/events_app/draw.py`

---

## 2. Общая схема

```
Postman / приложение
        │
        │  http://localhost:8080/api/users/auth/login/
        ▼
   nginx (gateway)
        │
        ├── /api/users/*      →  user-service:8001   →  user_db
        ├── /api/wishlists/*  →  wishlist-service:8002 → wishlist_db
        ├── /api/events/*     →  events-service:8003  → events_db
        └── /api/chat/*       →  chat-service:8004    → chat_db

user-service ──► redis (OTP)
events-service ──HTTP──► user-service, wishlist-service (internal API)
chat-service ──HTTP──► events-service (internal API)
```

---

## 3. Папка shared

Общий код для всех 4 сервисов. Не запускается сам — импортируется.

| Файл | Назначение |
|------|------------|
| `config.py` | Чтение переменных из `.env`, URL сервисов |
| `otp.py` | Генерация и проверка OTP через Redis |
| `jwt_auth.py` | Проверка JWT в сервисах без своей таблицы User |
| `clients.py` | HTTP-клиенты для вызова других сервисов |
| `permissions.py` | `IsInternalService` — проверка `X-Service-Token` |
| `django_utils.py` | Общие настройки JWT, списки middleware |

### Пример: Events вызывает User

```python
# shared/clients.py
user = UserServiceClient().get_user(user_id)
# → GET http://user-service:8001/api/internal/users/{id}/
#   Header: X-Service-Token: ...
```

---

## 4. Сервис User

**Путь:** `services/user/`  
**Порт:** 8001  
**БД:** `user_db`

### Структура

```
services/user/
├── manage.py              # точка входа Django
├── config/
│   ├── settings.py        # настройки
│   └── urls.py            # /api/ → users.urls
└── users/
    ├── models.py          # модель User
    ├── views.py           # логика эндпоинтов
    ├── urls.py            # маршруты auth, profile
    ├── serializers.py     # User → JSON
    ├── schemas.py         # Pydantic-валидация
    ├── services.py        # RegistrationStore (Redis)
    ├── permissions.py     # IsSuperAdmin
    └── management/commands/seed_superadmin.py
```

### Модель User (`models.py`)

```python
User:
  id          UUID      # уникальный id
  phone       str       # логин (уникальный)
  password    hash      # хеш пароля
  role        enum      # SUPERADMIN / ORGANIZER / USER
  avatar_url  str
  description str
  is_verified bool      # прошёл OTP?
```

### Регистрация — по шагам

**Шаг 1:** `POST /api/users/auth/register/`

```
Клиент → {phone, password}
    → Pydantic проверяет (пароль ≥ 8 символов)
    → RegistrationStore кладёт хеш пароля в Redis
    → OTPService генерирует код, кладёт в Redis, пишет в лог
    → Ответ: "OTP sent"
```

**Шаг 2:** `POST /api/users/auth/verify-otp/`

```
Клиент → {phone, code}
    → OTPService.verify (или cheat code 000000)
    → Достаёт хеш пароля из Redis
    → Создаёт User с role=USER
    → Выдаёт JWT access + refresh
```

### Логин

```
POST /api/users/auth/login/  {phone, password}
    → User.objects.filter(phone=...)
    → user.check_password(password)
    → get_tokens_for_user(user)  # JWT с user_id и role
```

### Internal API (для других сервисов)

| URL | Кто вызывает |
|-----|--------------|
| `GET /api/internal/users/{id}/` | Events, Chat |
| `POST /api/internal/users/bulk/` | при необходимости пачкой |

---

## 5. Сервис Wishlist

**Путь:** `services/wishlist/`  
**Порт:** 8002  
**БД:** `wishlist_db`

### Модели

```python
Wishlist:
  id, user_id, title, description, is_primary

WishlistItem:
  id, wishlist_id, title, link, description, estimated_price
```

`user_id` — UUID из User Service (связи между БД нет, только id).

### Особенность

У Wishlist Service **нет своей таблицы User**.  
JWT проверяется через `shared/jwt_auth.py` — из токена берётся `user_id`.

### Основной wishlist

У пользователя может быть много wishlist, но один `is_primary=True`.  
Эндпоинт `POST /{id}/set-primary/` сбрасывает флаг у остальных.

---

## 6. Сервис Events

**Путь:** `services/events/`  
**Порт:** 8003  
**БД:** `events_db`

### Модели

```python
Event:
  organizer_id, title, description
  min_gift_amount, max_gift_amount
  start_date, end_date, registration_deadline
  status, draw_completed

EventParticipant:
  event_id, user_id, wishlist_id, gift_sent

EventAssignment:
  event_id, santa_user_id, recipient_user_id
```

### Создание мероприятия

```
POST /api/events/
    → Проверка: request.user.is_organizer
    → Pydantic валидирует даты и суммы
    → Event.objects.create(..., status=CREATED)
```

### Join (участие)

```
POST /api/events/{id}/join/
    → can_join_event: status CREATED/ACTIVE и deadline не прошёл
    → EventParticipant.objects.get_or_create
```

### Жеребьёвка

```
POST /api/events/{id}/draw/
    → Только организатор
    → compute_secret_santa_assignments(participant_ids)
    → bulk_create EventAssignment
    → draw_completed = True
```

### My Assignment

```
GET /api/events/{id}/my-assignment/
    → Найти EventAssignment где santa_user_id = текущий user
    → Через UserServiceClient — данные получателя
    → Через WishlistServiceClient — wishlist получателя
```

**Важно:** пользователь видит **только свою** пару, не всех.

---

## 7. Сервис Chat

**Путь:** `services/chat/`  
**Порт:** 8004  
**БД:** `chat_db`

### Модели

```python
ChatRoom:
  event_id, santa_user_id, recipient_user_id

ChatMessage:
  room_id, sender_user_id, sender_role (SANTA/RECIPIENT), text
```

### Анонимность

В ответе API **нет имён** — только `sender_role: "SANTA"` или `"RECIPIENT"`.

### Доступ

- Чат только при `event.status = ACTIVE` и `draw_completed = True`
- Писать могут только двое из пары + SUPERADMIN
- Проверка пары через `EventsServiceClient().get_assignment()`

---

## 8. Nginx и Docker

### nginx/nginx.conf

Перенаправляет запросы:

```
/api/users/auth/login/
    → http://user-service:8001/api/auth/login/
```

Обрати внимание: `/api/users/` заменяется на `/api/` у сервиса.

### docker-compose.yml

| Сервис | Образ/сборка | Зависит от |
|--------|--------------|------------|
| postgres | postgres:16 | — |
| redis | redis:7 | — |
| user-service | Dockerfile | postgres, redis |
| wishlist-service | Dockerfile | postgres, user |
| events-service | Dockerfile | postgres, user, wishlist |
| chat-service | Dockerfile | postgres, events |
| gateway | nginx | все сервисы |

При старте `user-service` выполняет:

```bash
python manage.py migrate
python manage.py seed_superadmin
python manage.py runserver 0.0.0.0:8001
```

### docker/postgres/init-databases.sh

При первом запуске PostgreSQL создаёт 4 базы данных.

---

## 9. Файл .env

| Переменная | Зачем |
|------------|-------|
| `JWT_SECRET_KEY` | Подпись JWT (одинаковый во всех сервисах) |
| `SERVICE_INTERNAL_TOKEN` | Секрет для internal API |
| `OTP_CHEAT_CODE` | Тестовый OTP (`000000`) |
| `SUPERADMIN_PHONE/PASSWORD` | Данные суперадмина при seed |
| `POSTGRES_*` | Подключение к БД |
| `REDIS_URL` | Redis для OTP |
| `USER_SERVICE_URL` и др. | Адреса сервисов внутри Docker-сети |

---

## 10. Как читать код

Рекомендуемый порядок изучения:

1. `services/user/users/urls.py` — какие есть URL
2. `services/user/users/views.py` — что делает каждый
3. `services/user/users/models.py` — структура данных
4. То же для wishlist → events → chat
5. `shared/clients.py` — как сервисы общаются
6. `docker-compose.yml` — как всё запускается

### Шаблон любого эндпоинта

```python
class SomeView(APIView):
    permission_classes = [IsAuthenticated]  # кто может

    def post(self, request):
        payload = SomeSchema.model_validate(request.data)  # Pydantic
        # ... логика с models ...
        return Response(serializer.data, status=201)
```

---

## 11. Пошаговый сценарий руками

Инструмент: **Postman** или curl.  
Base URL: `http://localhost:8080`

### Шаг 0: Запуск

```bash
cd secret_santa
docker compose up --build
```

---

### Шаг 1: Логин суперадмина

```
POST http://localhost:8080/api/users/auth/login/
Content-Type: application/json

{
  "phone": "+79990000000",
  "password": "SuperAdmin123!"
}
```

**Ответ:** скопируй `access` токен.

---

### Шаг 2: Регистрация обычного пользователя

```
POST /api/users/auth/register/
{"phone": "+79991111111", "password": "Password123!"}

POST /api/users/auth/verify-otp/
{"phone": "+79991111111", "code": "000000"}
```

Сохрани `user.id` из ответа.

---

### Шаг 3: Назначить организатора

```
PATCH /api/users/admin/users/{USER_ID}/role/
Authorization: Bearer {SUPERADMIN_ACCESS_TOKEN}

{"role": "ORGANIZER"}
```

---

### Шаг 4: Логин организатора

```
POST /api/users/auth/login/
{"phone": "+79991111111", "password": "Password123!"}
```

Дальше используй **токен организатора**.

---

### Шаг 5: Создать wishlist

```
POST /api/wishlists/
Authorization: Bearer {ORGANIZER_TOKEN}

{"title": "Мои желания", "description": "На Новый год"}
```

```
POST /api/wishlists/{WISHLIST_ID}/items/
{"title": "Книга", "link": "https://...", "estimated_price": 1500}
```

---

### Шаг 6: Создать мероприятие

```
POST /api/events/
Authorization: Bearer {ORGANIZER_TOKEN}

{
  "title": "Офисный Тайный Санта 2026",
  "description": "Бюджет 1000-3000",
  "min_gift_amount": 1000,
  "max_gift_amount": 3000,
  "start_date": "2026-12-01T00:00:00Z",
  "end_date": "2026-12-31T23:59:59Z",
  "registration_deadline": "2026-12-20T23:59:59Z"
}
```

Сохрани `event.id`.

---

### Шаг 7: Зарегистрировать второго участника и присоединить обоих

Повтори регистрацию для `+79992222222`, затем:

```
POST /api/events/{EVENT_ID}/join/
Authorization: Bearer {TOKEN_УЧАСТНИКА}
```

(каждый участник join'ится со своим токеном)

Или организатор добавляет вручную:

```
POST /api/events/{EVENT_ID}/participants/
{"user_ids": ["uuid-1", "uuid-2"]}
```

---

### Шаг 8: Выбрать wishlist для мероприятия

```
PATCH /api/events/{EVENT_ID}/participation/
{"wishlist_id": "{WISHLIST_ID}"}
```

---

### Шаг 9: Начать и провести жеребьёвку

```
POST /api/events/{EVENT_ID}/start/
POST /api/events/{EVENT_ID}/draw/
```

---

### Шаг 10: Узнать своего подопечного

```
GET /api/events/{EVENT_ID}/my-assignment/
Authorization: Bearer {TOKEN_УЧАСТНИКА}
```

---

### Шаг 11: Чат

```
GET /api/chat/events/{EVENT_ID}/room/
```

```
POST /api/chat/rooms/{ROOM_ID}/messages/
{"text": "Привет! Какой цвет тебе нравится?"}
```

---

## Карта файлов → функций

| Задача из ТЗ | Где в коде |
|--------------|------------|
| Регистрация + OTP | `user/views.py` RegisterView, VerifyOTPView |
| JWT login/logout | `user/views.py` LoginView, LogoutView |
| Роли | `user/models.py` UserRole, `user/permissions.py` |
| Wishlist CRUD | `wishlist/views.py` |
| Создание мероприятия | `events/views.py` EventListCreateView |
| Жеребьёвка | `events/views.py` EventDrawView + `draw.py` |
| Анонимный чат | `chat/views.py` |
| Docker | `docker-compose.yml` |
| Gateway | `nginx/nginx.conf` |

---

**Теория:** [BACKEND_BASICS.md](BACKEND_BASICS.md)  
**Краткая шпаргалка:** [../README.md](../README.md)
