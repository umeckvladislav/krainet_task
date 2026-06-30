# Secret Santa — backend (Django + DRF)

Микросервисная архитектура по ТЗ «Тайный Санта»: 4 изолированных Django-модуля с REST API, JWT, PostgreSQL, Redis, Docker.

## Стек

- **Python 3.12**, **Django 5**, **Django REST Framework**
- **JWT** (simplejwt + refresh blacklist)
- **Pydantic** — валидация входных DTO
- **PostgreSQL 16** — отдельная БД на сервис
- **Redis** — OTP-коды
- **Nginx** — API Gateway
- **Docker Compose** — развёртывание
- **pytest** — тесты

## Архитектура

```
Client → Nginx (:8080)
           ├── /api/users/      → User Service      (:8001)
           ├── /api/wishlists/  → Wishlist Service  (:8002)
           ├── /api/events/     → Events Service    (:8003)
           └── /api/chat/       → Chat Service      (:8004)
```

Межсервисное общение — REST + заголовок `X-Service-Token`.

## Быстрый старт

```bash
cd secret_santa
cp .env.example .env   # если .env ещё нет
docker compose up --build
```

API: **http://localhost:8080**

- `http://localhost:8080/` — информация об API (JSON)
- `http://localhost:8080/health` — проверка что gateway жив (`OK`)
- Рабочие эндпоинты: `/api/users/`, `/api/wishlists/`, `/api/events/`, `/api/chat/`

> В браузере на главной странице нет UI — это **REST API**, не сайт. Используй Postman, curl или `scripts/test_api_integration.py`.

Суперадмин создаётся автоматически:
- телефон: `+79990000000`
- пароль: `SuperAdmin123!`

OTP cheat code (для тестов): `000000` — смотрите также логи контейнера `user-service`.

## Сервисы и эндпоинты

### User (`/api/users/`)

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/auth/register/` | Регистрация, отправка OTP |
| POST | `/auth/verify-otp/` | Подтверждение OTP |
| POST | `/auth/login/` | Логин → JWT |
| POST | `/auth/refresh/` | Обновление access token |
| POST | `/auth/logout/` | Logout (blacklist refresh) |
| GET/PATCH | `/profile/` | Профиль |
| POST | `/profile/phone/` | Запрос смены телефона |
| POST | `/profile/phone/confirm/` | Подтверждение смены телефона |
| PATCH | `/admin/users/{id}/role/` | Назначение роли (SUPERADMIN) |

**Роли:** `SUPERADMIN` → `ORGANIZER` → `USER`

> **Postman:** полная коллекция — `postman/Secret_Santa_API.postman_collection.json`  
> Регистрация: `POST /api/users/auth/register/` (не `/api/users/register`)

### Wishlists (`/api/wishlists/`)

| Метод | URL | Описание |
|-------|-----|----------|
| GET/POST | `/` | Список / создание |
| GET/PATCH/DELETE | `/{id}/` | CRUD |
| POST | `/{id}/set-primary/` | Основной wishlist |
| POST | `/{id}/items/` | Добавить item |
| PATCH/DELETE | `/{id}/items/{item_id}/` | Редактировать item |

### Events (`/api/events/`)

| Метод | URL | Описание |
|-------|-----|----------|
| GET/POST | `/` | Список (`?category=active\|past\|archived`) / создание |
| GET/PATCH | `/{id}/` | Детали / редактирование |
| POST | `/{id}/start/` | Начать мероприятие |
| POST | `/{id}/complete/` | Завершить |
| POST | `/{id}/archive/` | Архивировать |
| POST | `/{id}/participants/` | Добавить участников (организатор) |
| POST | `/{id}/join/` | Присоединиться |
| PATCH | `/{id}/participation/` | Wishlist / gift_sent |
| POST | `/{id}/draw/` | Жеребьёвка |
| GET | `/{id}/my-assignment/` | Мой подопечный |

**Статусы:** `CREATED` → `ACTIVE` → `COMPLETED` → `ARCHIVED`

### Chat (`/api/chat/`)

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/events/{id}/room/` | Комната пары Санта–Подопечный |
| GET/POST | `/rooms/{id}/messages/` | История / отправка |

Сообщения без реальных имён — только роли `SANTA` / `RECIPIENT`.

## Пример сценария (curl)

```bash
BASE=http://localhost:8080

# 1. Логин суперадмина
curl -s -X POST $BASE/api/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"phone":"+79990000000","password":"SuperAdmin123!"}'

# 2. Назначить организатора (PATCH .../admin/users/{user_id}/role/ body: {"role":"ORGANIZER"})

# 3. Регистрация пользователя
curl -s -X POST $BASE/api/users/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"phone":"+79991111111","password":"Password123!"}'

curl -s -X POST $BASE/api/users/auth/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone":"+79991111111","code":"000000"}'
```

Дальше: создать wishlist, мероприятие, join, draw, my-assignment, chat.

## Структура проекта

```
secret_santa/
├── shared/                 # JWT, OTP, HTTP-клиенты, Pydantic-схемы
├── services/
│   ├── user/
│   ├── wishlist/
│   ├── events/
│   └── chat/
├── nginx/
├── docker/
├── docker-compose.yml
└── requirements-base.txt
```

## Тесты

```bash
# Локально без Docker (4 теста: auth + draw)
py -3 scripts/run_local_tests.py

# Полный API-сценарий (нужен docker compose up)
py -3 scripts/test_api_integration.py

# Всё сразу (Windows)
.\scripts\run_all_tests.ps1
```

В Docker:

```bash
docker compose exec user-service pytest users/tests/ -q
docker compose exec events-service pytest events_app/tests/ -q
```

**Windows без Docker:** см. [docs/SETUP_WINDOWS.md](docs/SETUP_WINDOWS.md)

Postman: импортируй `postman/Secret_Santa_API.postman_collection.json`

## Что демонстрирует проект для стажировки

- Django ORM, миграции, DRF View/APIView
- JWT + refresh + logout blacklist
- Ролевая модель и permissions
- Микросервисное разделение с internal API
- PostgreSQL + Redis + Docker Compose
- Pydantic-валидация
- pytest
- Алгоритм Secret Santa (derangement)
- Анонимный чат по ТЗ

## Переменные окружения

См. `.env.example`.

## Дополнительная документация

- [docs/BACKEND_BASICS.md](docs/BACKEND_BASICS.md) — полная теория backend для стажировки (23 раздела)
- [docs/PROJECT_WALKTHROUGH.md](docs/PROJECT_WALKTHROUGH.md) — разбор проекта по файлам и сценариям
- [docs/SETUP_WINDOWS.md](docs/SETUP_WINDOWS.md) — установка WSL2 + Docker на Windows