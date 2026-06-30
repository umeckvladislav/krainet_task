# Backend с нуля — теория для стажировки

Документ для тех, кто знает основы Python, но не понимает, как работает сервер, API, базы данных и Docker.

Читай по порядку — каждый раздел опирается на предыдущий.

---

## Содержание

### Основы
1. [Клиент и сервер](#1-клиент-и-сервер)
2. [HTTP — как программы общаются](#2-http--как-программы-общаются)
3. [REST API](#3-rest-api)
4. [Эндпоинты — что это такое](#4-эндпоинты--что-это-такое)
5. [Порты — что это и почему 8001, 8080](#5-порты--что-это-и-почему-8001-8080)
6. [JSON](#6-json)

### Python и данные
7. [Python для backend — что обязательно знать](#7-python-для-backend--что-обязательно-знать)
8. [База данных и SQL (подробно)](#8-база-данных-и-sql-подробно)

### Django
9. [Django — основы фреймворка](#9-django--основы-фреймворка)
10. [Django ORM на практике](#10-django-orm-на-практике)
11. [Django REST Framework (DRF) подробно](#11-django-rest-framework-drf-подробно)

### Безопасность и инфраструктура
12. [Аутентификация и JWT](#12-аутентификация-и-jwt)
13. [Redis и OTP](#13-redis-и-otp)
14. [Микросервисы vs монолит](#14-микросервисы-vs-монолит)
15. [Docker и Docker Compose (подробно)](#15-docker-и-docker-compose-подробно)

### Инструменты разработчика
16. [Git — от коммита до Merge Request](#16-git--от-коммита-до-merge-request)
17. [Linux и терминал](#17-linux-и-терминал)
18. [Тестирование (pytest)](#18-тестирование-pytest)
19. [CI/CD — что это и зачем](#19-cicd--что-это-и-зачем)

### Качество кода и собеседование
20. [SOLID, DRY, KISS — принципы чистого кода](#20-solid-dry-kiss--принципы-чистого-кода)
21. [Алгоритмы на собеседовании](#21-алгоритмы-на-собеседовании)
22. [Чеклист готовности к стажировке](#22-чеклист-готовности-к-стажировке)
23. [Словарь терминов](#23-словарь-терминов)

---

## 1. Клиент и сервер

**Клиент** — программа, которая *просит* что-то сделать:
- мобильное приложение,
- сайт в браузере,
- Postman,
- curl в терминале.

**Сервер (backend)** — программа, которая *принимает* запросы и отвечает:
- проверяет пароль,
- сохраняет данные в базу,
- возвращает список мероприятий.

```
[Телефон]  ──запрос──►  [Сервер]  ──►  [База данных]
[Телефон]  ◄──ответ───  [Сервер]  ◄──  [База данных]
```

В проекте «Тайный Санта» сервер — это 4 Python-программы (сервиса). Клиента (приложения) пока нет — ты можешь тестировать через Postman.

---

## 2. HTTP — как программы общаются

HTTP — язык общения клиента и сервера в интернете.

Каждый запрос состоит из:

| Часть | Пример | Смысл |
|-------|--------|-------|
| **Метод** | `GET`, `POST`, `PATCH`, `DELETE` | Что хочешь сделать |
| **URL** | `http://localhost:8080/api/users/auth/login/` | Куда обратиться |
| **Заголовки** | `Authorization: Bearer abc123` | Доп. информация |
| **Тело** | `{"phone":"+7999...","password":"..."}` | Данные (обычно JSON) |

Ответ сервера:

| Часть | Пример | Смысл |
|-------|--------|-------|
| **Код статуса** | `200`, `201`, `400`, `401`, `404`, `500` | Успех или ошибка |
| **Тело** | `{"access": "...", "user": {...}}` | Результат |

### Основные коды статуса

| Код | Значение | Когда бывает |
|-----|----------|--------------|
| 200 | OK | Запрос успешен |
| 201 | Created | Что-то создано (регистрация, wishlist) |
| 204 | No Content | Успех, но тело пустое (logout) |
| 400 | Bad Request | Неверные данные (короткий пароль) |
| 401 | Unauthorized | Не залогинен / неверный токен |
| 403 | Forbidden | Залогинен, но нет прав |
| 404 | Not Found | Объект не найден |
| 500 | Server Error | Ошибка на сервере |

---

## 3. REST API

**API** (Application Programming Interface) — набор «ручек», к которым клиент обращается.

**REST** — стиль организации API через HTTP:

| Метод | Действие | Пример |
|-------|----------|--------|
| GET | Получить | Список wishlist |
| POST | Создать | Новое мероприятие |
| PATCH | Частично изменить | Обновить профиль |
| DELETE | Удалить | Удалить wishlist |

**Эндпоинт** — одна конкретная «ручка» на сервере (метод + адрес). Подробно — в [следующем разделе](#4-эндпоинты--что-это-такое).

**REST API** в нашем проекте — все адреса вида `/api/users/...`, `/api/events/...` и т.д.

---

## 4. Эндпоинты — что это такое

Если коротко: **эндпоинт (endpoint)** — это **конкретный адрес на сервере + действие**, которое ты хочешь выполнить.

Слово *endpoint* переводится как «конечная точка» — место, куда клиент «приходит» со своим запросом.

---

### Аналогия из жизни

Представь **банк**:

| Что делаешь | Аналог эндпоинта |
|-------------|------------------|
| Встал в очередь «Открыть счёт» | Один эндпоинт |
| Встал в очередь «Снять деньги» | Другой эндпоинт |
| Позвонил в call-центр | Ещё один эндпоинт |

Один и тот же банк (сервер), но **разные окна** для разных задач.  
Каждое окно — это эндпоинт.

В приложении «Тайный Санта»:
- «Войти» → эндпоинт логина
- «Создать wishlist» → другой эндпоинт
- «Провести жеребьёвку» → третий эндпоинт

---

### Из чего состоит эндпоинт

Эндпоинт — это **не просто ссылка**. Это **два обязательных элемента**:

```
МЕТОД  +  ПУТЬ (URL)
```

| Элемент | Что это | Пример |
|---------|---------|--------|
| **Метод** | *Что* хочешь сделать | `GET`, `POST`, `PATCH`, `DELETE` |
| **Путь** | *Куда* обращаешься | `/api/users/auth/login/` |

**Пример одного эндпоинта:**

```
POST  /api/users/auth/login/
```

Читается так: «Отправь на сервер **POST**-запрос по адресу `/api/users/auth/login/`».

---

### Полный URL — из чего он складывается

Когда в Postman пишешь:

```
http://localhost:8080/api/users/auth/login/
```

| Часть | Значение | Зачем |
|-------|----------|-------|
| `http://` | Протокол | Как общаться (HTTP) |
| `localhost` | Хост | Какой компьютер (твой ПК) |
| `:8080` | Порт | Какая «дверь» (Nginx) |
| `/api/users/auth/login/` | Путь | **Сам эндпоинт** (куда внутри сервера) |

На стажировке слово «эндпоинт» чаще всего имеют в виду именно **путь + метод**, а не весь URL целиком.

---

### Один адрес — разные эндпоинты

Важный момент: **один и тот же путь может быть разными эндпоинтами**, если метод другой.

Пример — `/api/wishlists/`:

| Эндпоинт | Метод | Что делает |
|----------|-------|------------|
| №1 | `GET /api/wishlists/` | Получить **список** своих wishlist |
| №2 | `POST /api/wishlists/` | **Создать** новый wishlist |

Путь одинаковый, но это **два разных эндпоинта**, потому что метод разный.

---

### Примеры эндпоинтов из нашего проекта

**User Service — вход и регистрация:**

| Эндпоинт | Человеческий смысл |
|----------|-------------------|
| `POST /api/users/auth/register/` | «Хочу зарегистрироваться» |
| `POST /api/users/auth/verify-otp/` | «Вот код из SMS» |
| `POST /api/users/auth/login/` | «Войти с телефоном и паролем» |
| `GET /api/users/profile/` | «Покажи мой профиль» |
| `PATCH /api/users/profile/` | «Измени мой аватар или описание» |

**Events — мероприятия:**

| Эндпоинт | Человеческий смысл |
|----------|-------------------|
| `POST /api/events/` | «Создай мероприятие» |
| `POST /api/events/{id}/join/` | «Хочу участвовать» |
| `POST /api/events/{id}/draw/` | «Проведи жеребьёвку» |
| `GET /api/events/{id}/my-assignment/` | «Кому я дарю подарок?» |

`{id}` — **параметр в пути**: вместо `{id}` подставляется реальный UUID мероприятия, например:

```
GET /api/events/a1b2c3d4-....../my-assignment/
```

---

### Query-параметры (после `?`)

Иногда к пути добавляют фильтры через `?`:

```
GET /api/events/?category=active
```

| Часть | Тип |
|-------|-----|
| `/api/events/` | Путь эндпоинта |
| `?category=active` | Query-параметр (фильтр: только активные) |

Это **тот же эндпоинт** `GET /api/events/`, просто с уточнением «покажи только active».

---

### Что происходит, когда ты вызываешь эндпоинт

```
1. Postman отправляет:  POST /api/users/auth/login/  + JSON с паролем
2. Nginx получает запрос на порту 8080
3. Nginx перенаправляет в User Service (порт 8001)
4. Django смотрит urls.py — какой view обработает этот путь
5. views.py (LoginView) проверяет пароль
6. Сервер отвечает JSON: { "access": "...", "user": {...} }
```

**Эндпоинт** — это «входная дверь».  
**View** (в Django) — «сотрудник за этой дверью», который выполняет работу.

Связь в коде (`services/user/users/urls.py`):

```python
path("auth/login/", LoginView.as_view())   # ← этот path = часть эндпоинта
```

Полный путь собирается из нескольких `urls.py`:

```
config/urls.py:     path("api/", include("users.urls"))
users/urls.py:      path("auth/login/", LoginView)
nginx:              /api/users/ → user-service

Итого для клиента:  POST /api/users/auth/login/
```

---

### API vs эндпоинт — в чём разница

| Термин | Что означает |
|--------|--------------|
| **API** | Весь набор «ручек» целиком (как меню в ресторане) |
| **Эндпоинт** | Одна «ручка» из этого меню (одно блюдо) |

Пример:
- **API** User Service — все `/api/users/...` (логин, профиль, роли…)
- **Эндпоинт** — только `POST /api/users/auth/login/`

---

### Частые ошибки новичков

**1. «Эндпоинт — это просто URL»**  
Нет. URL без метода — неполная информация.  
`GET /api/events/` и `POST /api/events/` — разные эндпоинты.

**2. «Эндпоинт — это файл в проекте»**  
Нет. Эндпоинт — то, что видит **клиент снаружи**.  
В коде ему соответствует связка `urls.py` + `views.py`.

**3. «Один view = один эндпоинт»**  
Часто да, но один класс `APIView` может обрабатывать и `GET`, и `POST` на одном пути — тогда это два эндпоинта в одном view.

---

### Как тренироваться понимать эндпоинты

1. Открой `README.md` проекта — таблица «Метод | URL | Описание».
2. Для каждой строки спроси себя: *«Что я хочу сделать руками в приложении?»*
3. В Postman повтори запрос и посмотри ответ.
4. Найди этот URL в `urls.py` и `views.py` — увидишь код за «ручкой».

---

## 5. Порты — что это и почему 8001, 8080

### Аналогия

Компьютер — это **дом**.  
**IP-адрес** (например `127.0.0.1` = `localhost`) — адрес дома.  
**Порт** — номер **квартиры** в этом доме.

На одном компьютере может работать много программ одновременно. Чтобы клиент попал в нужную, каждая программа слушает **свой порт**.

```
localhost:8080  →  Nginx (единая входная дверь)
localhost:8001  →  User Service
localhost:8002  →  Wishlist Service
localhost:8003  →  Events Service
localhost:8004  →  Chat Service
localhost:5432  →  PostgreSQL (база данных)
localhost:6379  →  Redis
```

### Почему именно 8000+?

Это **не правило**, а **традиция** для разработки:

- Порты **0–1023** — «системные» (80 — HTTP, 443 — HTTPS). Нужны права администратора.
- **8000, 8080, 3000, 5000** — разработчики выбирают их просто потому, что так принято и они свободны.
- **8080** часто используют как «альтернативный веб-порт» (вместо 80).

В нашем проекте:
- **8080** — Nginx, сюда стучится Postman/клиент.
- **8001–8004** — внутренние сервисы, снаружи Docker их не обязательно открывать.

### localhost

`localhost` (или `127.0.0.1`) — «этот же компьютер».  
Когда пишешь `http://localhost:8080`, ты обращаешься к программе на своём ПК.

---

## 6. JSON

**JSON** — текстовый формат для обмена данными. Похож на словарь Python:

```json
{
  "phone": "+79991111111",
  "password": "Password123!",
  "role": "USER"
}
```

В Python это соответствует `dict`. Django/DRF автоматически превращает JSON в Python-объекты и обратно.

### Типы данных в JSON

| JSON | Python |
|------|--------|
| `"text"` | `str` |
| `123` | `int` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |
| `[1, 2, 3]` | `list` |
| `{"a": 1}` | `dict` |

---

## 7. Python для backend — что обязательно знать

Backend на Django — это всё ещё **Python**. Тебе не нужно знать язык на уровне соревнований, но базовые конструкции должны читаться «на автомате».

### Типы данных

| Тип | Что хранит | Пример | Когда на backend |
|-----|------------|--------|------------------|
| `str` | Текст | `"+79991111111"` | телефон, название мероприятия |
| `int` | Целое число | `42` | счётчики, ID (иногда) |
| `float` | Дробное | `99.99` | реже; для денег лучше `Decimal` |
| `bool` | Да/нет | `True`, `False` | флаги: `is_verified`, `draw_completed` |
| `None` | «Ничего» | `wishlist_id = None` | опциональное поле |

```python
phone: str = "+79991111111"
is_verified: bool = False
gift_amount = None  # пока не указали
```

### list, dict, tuple, set

**list** — упорядоченный список, можно менять:

```python
participants = [uuid1, uuid2, uuid3]
participants.append(uuid4)
```

**dict** — словарь «ключ → значение». JSON в Python — это почти всегда `dict`:

```python
login_data = {"phone": "+7999...", "password": "Password123!"}
mapping = {santa_id: recipient_id}  # как в draw.py
```

**tuple** — «замороженный» список, часто для фиксированных пар:

```python
pair = ("event", "user_id")  # unique_together в Meta модели
```

**set** — множество уникальных элементов, быстрая проверка «есть ли»:

```python
ids = {uuid1, uuid2, uuid3}
if user_id in ids:
    ...
```

### if / for / while

```python
if event.status == "CREATED":
    event.status = "ACTIVE"
elif event.status == "COMPLETED":
    return  # ничего не делаем
else:
    raise ValueError("Unknown status")

for participant in event.participants.all():
    print(participant.user_id)

while attempts < 1000:
    attempts += 1
    # попробовать снова (как в жеребьёвке)
```

На backend чаще всего `for` — по queryset ORM или списку ID.

### functions, classes, OOP, inheritance, self

**Функция** — именованный блок логики:

```python
def compute_secret_santa_assignments(participant_ids: list) -> dict:
    ...
```

**Класс** — шаблон объекта с данными и методами:

```python
class OTPService:
    def __init__(self, redis_url: str):
        self._client = redis.from_url(redis_url)

    def create(self, phone: str, purpose: str) -> str:
        ...
```

- **`self`** — ссылка на текущий объект. В методах класса первый аргумент почти всегда `self`.
- **Наследование** — один класс расширяет другой:

```python
class User(AbstractBaseUser, PermissionsMixin):  # наследует поведение Django
    phone = models.CharField(...)
```

В проекте «Тайный Санта»:
- `User` наследует `AbstractBaseUser` — получает работу с паролями (`set_password`, `check_password`).
- `RegisterView(APIView)` наследует `APIView` — получает методы `get`, `post` и т.д.

### try / except

Обработка ошибок без падения всего сервера:

```python
try:
    payload = RegisterRequest.model_validate(request.data)
except PydanticValidationError as exc:
    return Response({"detail": exc.errors()}, status=400)

try:
    mapping = compute_secret_santa_assignments(participant_ids)
except DrawError as exc:
    return Response({"detail": str(exc)}, status=400)
```

**Правило:** лови **конкретные** исключения, не голый `except:`.

### Comprehensions (генераторные выражения)

Короткая запись циклов — часто в backend:

```python
# list comprehension
assignments = [
    EventAssignment(event=event, santa_user_id=s, recipient_user_id=r)
    for s, r in mapping.items()
]

# dict comprehension
phones_by_id = {str(u.id): u.phone for u in users}

# filter через list comprehension
active = [e for e in events if e.status == "ACTIVE"]
```

### modules / import

Код разбит на **файлы-модули**. Импорт подключает код из другого файла:

```python
from users.models import User, UserRole
from events_app.draw import compute_secret_santa_assignments
from shared.otp import OTPService
```

Структура проекта:

```
shared/          — общий код (JWT, OTP, клиенты)
services/user/   — User Service
services/events/ — Events Service
```

### venv (виртуальное окружение)

**venv** — изолированная папка с Python и пакетами **только для этого проекта**.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements-base.txt
```

Зачем: чтобы Django 5 на одном проекте не конфликтовал с Django 3 на другом.

В Docker venv не нужен — зависимости ставятся в образ.

### Что практиковать

| Тема | Упражнение |
|------|------------|
| dict/list | Разобрать JSON из Postman в Python-структуры |
| functions | Написать функцию валидации телефона |
| classes | Класс «RegistrationStore» с методами save/get |
| try/except | Обработать `DoesNotExist` при `User.objects.get()` |
| comprehensions | Из списка events получить только `title` |
| import | Найти, откуда импортируется `OTPService` |

---

## 8. База данных и SQL (подробно)

### Таблицы, строки, столбцы

**База данных** — набор **таблиц**. Таблица — как лист Excel:

| Понятие | SQL | Аналогия |
|---------|-----|----------|
| Таблица | `users` | Лист «Пользователи» |
| Строка (row) | одна запись | Один пользователь |
| Столбец (column) | `phone`, `role` | Поле анкеты |

**users** (упрощённо):

| id | phone | role | password_hash |
|----|-------|------|---------------|
| uuid-1 | +79991111111 | USER | pbkdf2_sha256$... |
| uuid-2 | +79992222222 | ORGANIZER | pbkdf2_sha256$... |

**events**:

| id | title | status | organizer_id |
|----|-------|--------|--------------|
| uuid-10 | Новый год 2026 | ACTIVE | uuid-2 |

### PK и FK

| Термин | Расшифровка | Смысл |
|--------|-------------|-------|
| **PK** (Primary Key) | Первичный ключ | Уникальный ID строки. В проекте — `UUID`. |
| **FK** (Foreign Key) | Внешний ключ | Ссылка на PK другой таблицы |

Пример: `EventParticipant.event` — FK на таблицу `events`:

```python
event = models.ForeignKey(Event, related_name="participants", on_delete=models.CASCADE)
```

`organizer_id` в `Event` — просто UUID (микросервисы: пользователь живёт в другой БД, поэтому без FK на `users`).

### SELECT, INSERT, UPDATE, DELETE, WHERE

| Команда | Что делает | SQL | Django ORM |
|---------|------------|-----|------------|
| SELECT | Прочитать | `SELECT * FROM users WHERE phone = '+7999...'` | `User.objects.filter(phone="+7999...")` |
| INSERT | Создать | `INSERT INTO events (title, status) VALUES ('НГ', 'CREATED')` | `Event.objects.create(title="НГ", status="CREATED")` |
| UPDATE | Изменить | `UPDATE events SET status = 'ACTIVE' WHERE id = '...'` | `event.status = "ACTIVE"; event.save()` |
| DELETE | Удалить | `DELETE FROM event_assignments WHERE event_id = '...'` | `EventAssignment.objects.filter(event=event).delete()` |

**WHERE** — фильтр строк:

```sql
SELECT id, title FROM events WHERE status = 'ACTIVE' AND organizer_id = 'uuid-2';
```

```python
Event.objects.filter(status=EventStatus.ACTIVE, organizer_id=organizer_uuid)
```

### JOIN — inner и left (с примерами)

**JOIN** — объединить данные из двух таблиц.

**INNER JOIN** — только строки, где есть совпадение в обеих таблицах:

```sql
SELECT e.title, p.user_id
FROM events e
INNER JOIN event_participants p ON p.event_id = e.id
WHERE e.status = 'ACTIVE';
```

«Покажи участников только тех мероприятий, где участник реально есть».

**LEFT JOIN** — все строки из левой таблицы + совпадения справа (или NULL):

```sql
SELECT e.title, p.user_id
FROM events e
LEFT JOIN event_participants p ON p.event_id = e.id;
```

«Все мероприятия, даже без участников».

В Django ORM JOIN делается через связи:

```python
# INNER JOIN через filter по related field
EventParticipant.objects.filter(event__status="ACTIVE")

# prefetch_related — отдельные запросы, но без N+1
Event.objects.prefetch_related("participants")
```

### Индексы (indexes)

**Индекс** — «оглавление» для быстрого поиска по столбцу.

Без индекса БД перебирает все строки (full scan). С индексом — быстрый поиск.

```python
phone = models.CharField(max_length=20, unique=True, db_index=True)
organizer_id = models.UUIDField(db_index=True)
```

Индексы ускоряют `WHERE`, но замедляют `INSERT`/`UPDATE` (нужно обновлять индекс). Не индексируй всё подряд.

### Транзакции и `transaction.atomic`

**Транзакция** — набор операций «всё или ничего». Если одна часть упала — откатывается всё.

Пример из Events Service — жеребьёвка:

```python
from django.db import transaction

with transaction.atomic():
    EventAssignment.objects.filter(event=event).delete()
    EventAssignment.objects.bulk_create([...])
    event.draw_completed = True
    event.status = EventStatus.ACTIVE
    event.save(update_fields=["draw_completed", "status", "updated_at"])
```

Если `bulk_create` упадёт — старые назначения не удалятся «наполовину», изменения откатятся.

### ORM — напоминание

ORM (Object-Relational Mapping) — работа с БД через Python-классы:

```python
User.objects.filter(phone="+79991111111").exists()
Event.objects.create(title="Новый год", organizer_id=user.id)
```

Django сам генерирует SQL. На стажировке могут спросить и SQL, и ORM — знай оба уровня.

### PostgreSQL

**PostgreSQL** — мощная реляционная СУБД. Популярна в production и на собеседованиях.

В проекте «Тайный Санта» — **4 отдельные базы** в одном PostgreSQL:

| База | Сервис |
|------|--------|
| `user_db` | User Service |
| `wishlist_db` | Wishlist Service |
| `events_db` | Events Service |
| `chat_db` | Chat Service |

Порт по умолчанию: `5432`.

### Миграции

Когда меняешь `models.py`, Django создаёт **файл миграции** — инструкцию изменения схемы БД.

```bash
python manage.py makemigrations   # создать миграцию
python manage.py migrate          # применить к БД
python manage.py showmigrations   # статус миграций
```

Файлы лежат в `*/migrations/0001_initial.py`. Их **коммитят в Git** — иначе у коллег другая схема БД.

### ACID

Свойства надёжных транзакций:

| Буква | Значение | Простыми словами |
|-------|----------|------------------|
| **A** Atomicity | Атомарность | Всё выполнилось или ничего |
| **C** Consistency | Согласованность | БД остаётся в допустимом состоянии |
| **I** Isolation | Изолированность | Параллельные транзакции не мешают друг другу |
| **D** Durability | Долговечность | После commit данные не пропадут при сбое |

Жеребьёвка с `transaction.atomic()` — как раз про **A**.

---

## 9. Django — основы фреймворка

**Django** — Python-фреймворк для веб-приложений. Даёт структуру, ORM, админку, миграции.

### Компоненты Django

| Компонент | Файл | Зачем |
|-----------|------|-------|
| **Models** | `models.py` | Описание таблиц БД |
| **Views** | `views.py` | Логика обработки запроса |
| **URLs** | `urls.py` | Маршрут: путь → view |
| **Settings** | `settings.py` | Конфигурация проекта |
| **Admin** | `admin.py` | Веб-панель для данных |
| **Migrations** | `migrations/` | Изменения схемы БД |

### Project vs App

| Уровень | Пример | Что внутри |
|---------|--------|------------|
| **Project** | `services/user/` | `config/` (settings, urls), `manage.py` |
| **App** | `users/` | models, views, urls, serializers |

Один project — один `manage.py`. В project может быть несколько apps.

В микросервисной архитектуре у нас **4 project** (4 `manage.py`), каждый со своими apps.

### MVT (Model — View — Template)

Django называет это MVT, по сути близко к MVC:

```
Запрос → URL → View → Model (БД) → View → Ответ
```

Для REST API вместо HTML-шаблонов — **JSON** через DRF Serializer.

```
POST /api/users/auth/login/
    → urls.py
    → LoginView (views.py)
    → User.objects.get(...) (models.py)
    → UserSerializer → JSON
```

### Важные ключи settings.py

| Ключ | Зачем | В проекте |
|------|-------|-----------|
| `SECRET_KEY` | Подпись сессий, JWT | из `.env` |
| `DEBUG` | Режим отладки | `True` в dev |
| `ALLOWED_HOSTS` | Какие домены разрешены | `["*"]` в dev |
| `INSTALLED_APPS` | Подключённые приложения | `users`, DRF, JWT |
| `DATABASES` | Подключение к PostgreSQL | `user_db` и т.д. |
| `AUTH_USER_MODEL` | Кастомная модель User | `"users.User"` |
| `REST_FRAMEWORK` | Настройки DRF | JWT auth, permissions |
| `MIDDLEWARE` | Цепочка обработки запроса | CORS, security, auth |
| `ROOT_URLCONF` | Главный urls.py | `"config.urls"` |

### manage.py — основные команды

```bash
python manage.py runserver 0.0.0.0:8001   # запуск сервера
python manage.py migrate                   # применить миграции
python manage.py makemigrations            # создать миграции
python manage.py createsuperuser           # админ-пользователь
python manage.py shell                     # Python-консоль с Django
python manage.py seed_superadmin           # кастомная команда проекта
python manage.py test                      # тесты (если настроены)
```

### Middleware

**Middleware** — прослойки, через которые проходит **каждый** запрос:

```
Запрос → SecurityMiddleware → SessionMiddleware → AuthMiddleware → ... → View
Ответ  ← ... ← View
```

Примеры: проверка CSRF, добавление заголовков безопасности, аутентификация.

В `common_middleware()` проекта — стандартный набор Django + CORS.

### Pydantic (в нашем проекте)

Помимо DRF Serializer для **ответов**, входные данные проверяются через **Pydantic**:

```python
class RegisterRequest(BaseModel):
    phone: str
    password: str = Field(min_length=8)
```

Если пароль короче 8 символов — ошибка **до** обращения к БД. Это быстрая валидация «на входе».

---

## 10. Django ORM на практике

### Пример модели

Из Events Service:

```python
class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organizer_id = models.UUIDField(db_index=True)
    title = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=EventStatus.choices, default=EventStatus.CREATED)
    draw_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "events"
        ordering = ["-created_at"]
```

### Типы полей (частые)

| Поле Django | SQL-тип (примерно) | Пример использования |
|-------------|-------------------|----------------------|
| `CharField` | VARCHAR | `phone`, `title`, `status` |
| `TextField` | TEXT | `description` |
| `IntegerField` | INTEGER | счётчики |
| `BooleanField` | BOOLEAN | `is_verified`, `gift_sent` |
| `DateTimeField` | TIMESTAMP | `created_at`, `start_date` |
| `DecimalField` | DECIMAL | `min_gift_amount` (деньги!) |
| `UUIDField` | UUID | `id`, `user_id` |
| `ForeignKey` | UUID + FK | `EventParticipant.event` |
| `URLField` | VARCHAR | `avatar_url` |

### CRUD

| Операция | ORM |
|----------|-----|
| **C**reate | `Event.objects.create(title="НГ", organizer_id=uid)` |
| **R**ead | `Event.objects.get(id=event_id)` |
| **U**pdate | `event.status = "ACTIVE"; event.save()` |
| **D**elete | `event.delete()` |

### filter, get, get_object_or_404

```python
# filter — QuerySet (0, 1 или много объектов)
User.objects.filter(role="ORGANIZER")
Event.objects.filter(status__in=["CREATED", "ACTIVE"])

# get — ровно один; если 0 или 2+ → исключение
user = User.objects.get(phone="+79991111111")

# get_object_or_404 — как get, но HTTP 404 в view
event = get_object_or_404(Event, id=event_id)
event = get_object_or_404(Event.objects.prefetch_related("participants"), id=event_id)
```

**Lookup-ы** через двойное подчёркивание:

```python
Event.objects.filter(participants__user_id=request.user.id)
Event.objects.filter(created_at__gte=some_date)
```

### exists, count, first

```python
if User.objects.filter(phone=phone).exists():
    return Response({"detail": "Already exists."}, status=400)

total = event.participants.count()
first_participant = event.participants.first()
```

| Метод | Когда использовать |
|-------|-------------------|
| `exists()` | Проверить «есть ли» — быстрее, чем `count() > 0` |
| `count()` | Нужно число |
| `first()` | Нужен один объект или `None` |

### ForeignKey, related_name, on_delete

```python
class EventParticipant(models.Model):
    event = models.ForeignKey(
        Event,
        related_name="participants",   # event.participants.all()
        on_delete=models.CASCADE,      # удали event → удали участников
    )
    user_id = models.UUIDField(db_index=True)
```

| `on_delete` | Поведение |
|-------------|-----------|
| `CASCADE` | Удаление родителя удаляет детей |
| `PROTECT` | Нельзя удалить родителя, пока есть дети |
| `SET_NULL` | FK становится NULL (нужен `null=True`) |

### select_related и prefetch_related (N+1)

**Проблема N+1:** для 100 events делаешь 1 запрос за events + 100 запросов за participants.

| Метод | Тип связи | SQL |
|-------|-----------|-----|
| `select_related` | ForeignKey, OneToOne | JOIN в одном запросе |
| `prefetch_related` | reverse FK, M2M | 2 запроса, но без N+1 |

В проекте:

```python
Event.objects.prefetch_related("participants")
ChatRoom.objects.prefetch_related("messages")
Wishlist.objects.prefetch_related("items")
```

### bulk_create, update, values_list

```python
# Массовая вставка (жеребьёвка)
EventAssignment.objects.bulk_create([
    EventAssignment(event=event, santa_user_id=s, recipient_user_id=r)
    for s, r in mapping.items()
])

# Обновление без загрузки объектов
EventParticipant.objects.filter(event=event).update(gift_sent=True)

# Только нужные поля — список кортежей
participant_ids = list(event.participants.values_list("user_id", flat=True))
```

### Примеры из проекта «Тайный Санта»

| Задача | Код |
|--------|-----|
| Проверка дубликата телефона | `User.objects.filter(phone=payload.phone).exists()` |
| Список events с участниками | `Event.objects.prefetch_related("participants")` |
| Жеребьёвка атомарно | `with transaction.atomic(): bulk_create(...)` |
| ID участников для draw | `values_list("user_id", flat=True)` |
| Кастомный User | `AUTH_USER_MODEL = "users.User"` |

---

## 11. Django REST Framework (DRF) подробно

**DRF** — расширение Django для REST API (JSON вместо HTML).

### Serializer — модель ↔ JSON

```python
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "phone", "role", "avatar_url", "description", "is_verified", "created_at"]
        read_only_fields = ["id", "role", "is_verified", "created_at"]
```

Использование:

```python
# Объект → JSON
data = UserSerializer(user).data

# Много объектов
data = EventListSerializer(queryset, many=True).data
```

### APIView — get, post, patch, delete

```python
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ...
        return Response({"detail": "OTP sent."}, status=status.HTTP_201_CREATED)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        ...
        return Response(UserSerializer(user).data)
```

| Метод HTTP | Метод view | CRUD |
|------------|------------|------|
| GET | `get()` | Read |
| POST | `post()` | Create |
| PATCH | `patch()` | Update (частично) |
| PUT | `put()` | Update (полностью) |
| DELETE | `delete()` | Delete |

### Response и коды статуса

```python
from rest_framework.response import Response
from rest_framework import status

return Response(serializer.data)                              # 200 по умолчанию
return Response(data, status=status.HTTP_201_CREATED)         # 201
return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
```

| Код | Константа DRF | Когда |
|-----|---------------|-------|
| 200 | `HTTP_200_OK` | Успешное чтение/обновление |
| 201 | `HTTP_201_CREATED` | Создано (регистрация, event) |
| 204 | `HTTP_204_NO_CONTENT` | Успех без тела (logout) |
| 400 | `HTTP_400_BAD_REQUEST` | Невалидные данные |
| 401 | `HTTP_401_UNAUTHORIZED` | Нет/неверный токен |
| 403 | `HTTP_403_FORBIDDEN` | Нет прав |
| 404 | `HTTP_404_NOT_FOUND` | Объект не найден |

### Permissions

| Класс | Кто может |
|-------|-----------|
| `AllowAny` | Все (регистрация, логин) |
| `IsAuthenticated` | Только с валидным JWT |
| Кастомный | Своя логика |

Кастомный permission из проекта:

```python
class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == UserRole.SUPERADMIN
        )
```

Internal API между сервисами:

```python
class IsInternalService(BasePermission):
    # проверяет заголовок X-Service-Token
```

### Authentication — JWT

В `settings.py`:

```python
REST_FRAMEWORK = common_rest_framework(
    "rest_framework_simplejwt.authentication.JWTAuthentication"
)
```

Клиент отправляет:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

DRF вызывает `JWTAuthentication` → `request.user` заполняется.

### ViewSet vs APIView

| | APIView | ViewSet |
|---|---------|---------|
| Стиль | Один класс — один/несколько методов HTTP | CRUD «из коробки» |
| URL | Явные path в urls.py | Router генерирует paths |
| Когда | Точный контроль (наш проект) | Стандартный REST ресурс |

Наш проект использует **APIView** — явные эндпоинты в `urls.py`, понятнее для обучения.

### Цепочка обработки запроса

```
1. HTTP-запрос (Postman / клиент)
2. Nginx (gateway:8080) → нужный сервис
3. Django Middleware
4. urls.py → View
5. Authentication (JWT)
6. Permissions (IsAuthenticated, IsSuperAdmin...)
7. View logic + Pydantic validation
8. ORM (models.py)
9. Serializer → Response (JSON)
10. HTTP-ответ
```

### Модуль status

Всегда используй константы, не «магические числа»:

```python
from rest_framework import status

status.HTTP_400_BAD_REQUEST   # не просто 400
status.HTTP_201_CREATED
```

---

## 12. Аутентификация и JWT

### Аутентификация vs авторизация

| Термин | Вопрос | Пример |
|--------|--------|--------|
| **Аутентификация** | *Кто ты?* | Логин + пароль → JWT |
| **Авторизация** | *Что тебе можно?* | USER не может создать event; ORGANIZER может |

Можно быть аутентифицированным (залогинен), но получить **403 Forbidden** — если нет прав на действие.

### Как работает логин

```
1. POST /api/users/auth/login/  {"phone": "...", "password": "..."}
2. User.objects.get(phone=...)  — найти пользователя
3. user.check_password(password) — сравнить с хешем
4. get_tokens_for_user(user) — выдать access + refresh
5. Ответ: {"access": "...", "refresh": "...", "user": {...}}
```

Код в `LoginView` (User Service):

```python
user = User.objects.get(phone=payload.phone)
if not user.check_password(payload.password):
    return Response({"detail": "Invalid credentials."}, status=401)
tokens = get_tokens_for_user(user)
return Response({**tokens, "user": UserSerializer(user).data})
```

### Хеш пароля

Пароль **никогда** не хранится открытым текстом.

```python
user.set_password("Password123!")  # хеширует и сохраняет в password
user.check_password("Password123!")  # True/False
```

В БД лежит строка вида `pbkdf2_sha256$...`. Даже при утечке БД пароли не восстановить напрямую.

### JWT — access и refresh

**JWT** (JSON Web Token) — подписанный «пропуск» с данными пользователя.

| Токен | Срок (в проекте) | Назначение |
|-------|------------------|------------|
| **access** | ~30 минут | Каждый API-запрос |
| **refresh** | ~7 дней | Получить новый access |

Структура JWT (упрощённо): `header.payload.signature`

В payload — `user_id`, `role`, срок действия (`exp`).

```python
def get_tokens_for_user(user) -> dict:
    refresh = RefreshToken.for_user(user)
    refresh["user_id"] = str(user.id)
    refresh["role"] = user.role
    return {"refresh": str(refresh), "access": str(refresh.access_token)}
```

### Bearer header

Клиент добавляет заголовок к **защищённым** эндпоинтам:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

В Postman: вкладка Authorization → Type: Bearer Token → вставить access.

### Refresh — обновление access

Когда access истёк (401):

```
POST /api/users/auth/refresh/
{"refresh": "..."}
→ {"access": "новый токен"}
```

### Logout и blacklist refresh

При logout refresh-токен попадает в **чёрный список** — его нельзя использовать повторно:

```python
def blacklist_refresh_token(raw_token: str) -> None:
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
    ...
```

Это важно: без blacklist украденный refresh работал бы до истечения срока (7 дней).

### Роли в проекте

```
SUPERADMIN  →  все права (роли, любые events)
ORGANIZER   →  создаёт мероприятия + права USER
USER        →  wishlist, участие в играх, чат
```

Проверка в view:

```python
if not request.user.is_organizer:
    return Response({"detail": "Only organizers can create events."}, status=403)
```

### JWT в микросервисах

Wishlist/Events/Chat **не хранят** User локально. JWT проверяется, из токена читаются `user_id` и `role`:

```python
class JWTUser:
    id: UUID
    role: str
```

User Service — единственный источник правды о пользователях.

---

## 13. Redis и OTP

### Redis — что это

**Redis** — быстрое хранилище «ключ → значение» **в оперативной памяти**.

| Свойство | Зачем backend-у |
|----------|-----------------|
| Очень быстрый | OTP, кеш, счётчики |
| TTL (время жизни) | Код сам исчезает через 5 минут |
| Простой API | `SET`, `GET`, `DEL` |

Порт в проекте: `6379`.

Redis **не заменяет** PostgreSQL — он для **временных** данных. Пользователи и events — в Postgres.

### OTP (One-Time Password)

**OTP** — одноразовый код для подтверждения телефона.

Поток регистрации:

```
1. POST /auth/register/  {phone, password}
2. Сервер генерирует код "483921"
3. Кладёт в Redis: ключ otp:register:+7999... → "483921", TTL 300 сек
4. (В production — SMS; у нас код в логах Docker)
5. POST /auth/verify-otp/  {phone, code}
6. Сервер сверяет с Redis → создаёт User → выдаёт JWT
7. Ключ из Redis удаляется (код одноразовый)
```

Код из проекта (`shared/otp.py`):

```python
class OTPService:
    def create(self, phone: str, purpose: str) -> str:
        code = self._generate_code()  # 6 цифр
        self._client.setex(self._key(phone, purpose), OTP_TTL_SECONDS, code)
        logger.info("OTP for %s (%s): %s", phone, purpose, code)
        return code

    def verify(self, phone: str, purpose: str, code: str) -> bool:
        if OTP_CHEAT_CODE and code == OTP_CHEAT_CODE:
            return True  # для тестов
        stored = self._client.get(self._key(phone, purpose))
        if stored and stored == code:
            self._client.delete(self._key(phone, purpose))
            return True
        return False
```

### Cheat code для разработки

В `.env`:

```
OTP_CHEAT_CODE=000000
```

Позволяет пройти verify без чтения логов — удобно для Postman и тестов (`test_register_and_verify_with_cheat_code`).

### RegistrationStore

Между register и verify пароль временно хранится в Redis (хеш), пока пользователь не подтвердит OTP:

```
register → Redis: otp + pending password hash
verify   → создать User → удалить из Redis
```

### Когда ещё используют Redis

| Сценарий | Пример |
|----------|--------|
| OTP / SMS-коды | наш проект |
| Кеш | список популярных events на 60 сек |
| Rate limiting | не больше 5 login/мин с одного IP |
| Очереди (Celery) | фоновые задачи |
| Сессии | альтернатива JWT (реже в API) |

---

## 14. Микросервисы vs монолит

### Монолит

Один большой проект — всё в одном:

```
Один Django-проект
├── users
├── wishlists
├── events
└── chat
```

**Плюсы:** проще деплой, одна БД, легче отладка, идеально для старта.  
**Минусы:** при росте — тяжело масштабировать части отдельно.

ТЗ проекта допускает монолит — это нормальный выбор для MVP.

### Микросервисы

Несколько **независимых** программ, каждая со своей задачей:

```
User Service      — только пользователи (порт 8001, user_db)
Wishlist Service  — только wishlist (порт 8002, wishlist_db)
Events Service    — только мероприятия (порт 8003, events_db)
Chat Service      — только чат (порт 8004, chat_db)
```

**Плюсы:**
- Масштабирование: можно поднять 3 копии Events, не трогая User
- Команды работают параллельно
- Падение Chat не роняет регистрацию

**Минусы:**
- Сложнее инфраструктура (Docker, gateway)
- Межсервисные вызовы по HTTP
- Нет FK между сервисами — только UUID
- Сложнее локальная отладка

Наш проект — **микросервисы на Django**: 4 отдельных `manage.py`, 4 БД, общение через REST.

### API Gateway (Nginx)

Клиенту неудобно знать 4 порта. **Nginx** — единая «входная дверь»:

```
localhost:8080/api/users/     →  user-service:8001
localhost:8080/api/wishlists/ →  wishlist-service:8002
localhost:8080/api/events/    →  events-service:8003
localhost:8080/api/chat/      →  chat-service:8004
```

Конфиг: `nginx/nginx.conf`.

### Internal API

Сервисы между собой вызывают **внутренние** эндпоинты с секретным заголовком:

```
X-Service-Token: internal-service-secret-token
```

Пример: Events Service спрашивает User Service «существует ли этот user_id?» через `UserServiceClient`.

Shared-код клиентов: `shared/clients.py`.

### Что выбрать на стажировке

На собеседовании важно **понимать trade-offs**, а не fanatically за один подход. Для pet-проекта и стажировки монолит часто достаточен; наш проект показывает микросервисы — это плюс в резюме.

---

## 15. Docker и Docker Compose (подробно)

### Зачем Docker

«У меня работает» — классика. Python 3.12, PostgreSQL 16, Redis, 4 сервиса — на другом ПК версии другие.

**Docker** упаковывает программу со всем окружением в **контейнер** — одинаково работает везде.

### Image vs Container

| | Image (образ) | Container (контейнер) |
|---|---------------|----------------------|
| Аналогия | Рецепт / ISO | Запущенная программа |
| Создание | `docker build` | `docker run` / `compose up` |
| Изменяемость | Неизменяемый слой | Живёт, пока не остановишь |

```dockerfile
# services/user/Dockerfile — рецепт образа
FROM python:3.12-slim
WORKDIR /app
COPY requirements-base.txt .
RUN pip install -r requirements-base.txt
COPY shared /app/shared
COPY services/user /app/services/user
EXPOSE 8001
```

### Dockerfile — основные инструкции

| Инструкция | Смысл |
|------------|-------|
| `FROM` | Базовый образ |
| `WORKDIR` | Рабочая папка внутри контейнера |
| `COPY` | Скопировать файлы в образ |
| `RUN` | Выполнить при сборке (pip install) |
| `EXPOSE` | Документирует порт |
| `CMD` / `command` | Что запускать |

### Volumes (тома)

**Volume** — данные **вне** контейнера, переживают перезапуск.

```yaml
volumes:
  postgres_data:                    # именованный том — данные БД

services:
  postgres:
    volumes:
      - postgres_data:/var/lib/postgresql/data
  user-service:
    volumes:
      - ./shared:/app/shared        # bind mount — код с хоста (hot reload)
      - ./services/user:/app/services/user
```

| Тип | Зачем |
|-----|-------|
| Named volume | PostgreSQL data — не терять при `down` |
| Bind mount | Меняешь код локально — сразу в контейнере |

### Networks (сети)

Docker Compose создаёт **внутреннюю сеть**. Сервисы обращаются друг к другу **по имени**:

```
user-service → postgres:5432
user-service → redis:6379
gateway      → user-service:8001
```

Снаружи Docker открыт только `8080` (gateway).

### docker-compose.yml — структура проекта

```yaml
services:
  postgres:       # БД
  redis:          # OTP
  user-service:   # migrate + seed + runserver
  wishlist-service:
  events-service:
  chat-service:
  gateway:        # nginx, ports: 8080:80

volumes:
  postgres_data:
```

`depends_on` + `healthcheck` — user-service ждёт, пока postgres и redis «здоровы».

### Команды Docker Compose

```bash
# Собрать образы и запустить всё
docker compose up --build

# В фоне
docker compose up -d --build

# Остановить контейнеры
docker compose down

# Остановить + удалить volumes (ОСТОРОЖНО: потеряешь БД)
docker compose down -v

# Логи всех сервисов
docker compose logs -f

# Логи одного сервиса (OTP коды здесь!)
docker compose logs -f user-service

# Зайти внутрь контейнера
docker compose exec user-service bash

# Выполнить команду
docker compose exec user-service python manage.py shell

# Пересобрать один сервис
docker compose up --build user-service

# Статус
docker compose ps
```

### .env — переменные окружения

Файл `.env` (не коммитится — есть `.env.example`):

```env
POSTGRES_USER=secret_santa
POSTGRES_PASSWORD=secret_santa
JWT_SECRET_KEY=dev-secret-key-change-me
INTERNAL_SERVICE_TOKEN=internal-service-secret-token
OTP_CHEAT_CODE=000000
DEBUG=True
```

Docker Compose подставляет `${POSTGRES_USER:-secret_santa}` — значение из `.env` или default.

**Правило:** секреты — в `.env`, не в коде. `.env` в `.gitignore`.

---

## 16. Git — от коммита до Merge Request

**Git** — система контроля версий. Хранит **историю** изменений кода и позволяет работать командой.

### Базовый workflow

```bash
git init                    # создать репозиторий (или git clone URL)
git clone https://gitlab.com/...   # скопировать с сервера
git status                  # что изменилось
git add users/models.py     # добавить файл в staging
git add .                   # добавить всё
git commit -m "feat: add Event draw endpoint"
git push origin main        # отправить на GitLab/GitHub
git pull                    # забрать изменения коллег
```

### Ветки (branches)

```bash
git checkout -b feature/event-draw    # создать и перейти
git branch                            # список веток
git checkout main                     # вернуться на main
git merge feature/event-draw          # влить ветку в main
```

**Зачем ветки:** `main` всегда рабочий; фича разрабатывается изолированно в `feature/...`.

### merge vs rebase (кратко)

| | merge | rebase |
|---|-------|--------|
| История | Сохраняет «ветвление» | Линейная, «как будто всё подряд» |
| Безопасность | Безопаснее для новичков | Не rebase public-ветки |
| На стажировке | merge чаще | rebase — по правилам команды |

Для стажировки достаточно: **создать ветку → коммиты → Merge Request**.

### Merge Request / Pull Request

**MR (GitLab)** / **PR (GitHub)** — запрос «влей мои изменения в main».

```
1. git checkout -b feature/jwt-auth
2. ... коммиты ...
3. git push -u origin feature/jwt-auth
4. В GitLab: Create Merge Request
5. Коллега делает code review
6. CI прогоняет тесты
7. Merge → код в main
```

### Конфликты (conflicts)

Когда двое изменили **одну строку** в одном файле — Git не знает, что выбрать.

```
<<<<<<< HEAD
status = EventStatus.ACTIVE
=======
status = EventStatus.CREATED
>>>>>>> feature/my-branch
```

Решение: вручную оставить нужный вариант, удалить маркеры, `git add`, `git commit`.

### .gitignore

Файлы, которые **не коммитят**:

```
.env
__pycache__/
*.pyc
.venv/
postgres_data/
.idea/
```

В проекте: `.gitignore` в корне.

### Conventional Commits (кратко)

Единый стиль сообщений:

| Префикс | Когда |
|---------|-------|
| `feat:` | Новая функция |
| `fix:` | Исправление бага |
| `docs:` | Документация |
| `refactor:` | Рефакторинг без смены поведения |
| `test:` | Тесты |
| `chore:` | Зависимости, конфиг |

Пример: `feat: add OTP verification endpoint`

---

## 17. Linux и терминал

### Зачем backend-разработчику Linux

На production серверах почти всегда **Linux**. Docker-контейнеры — тоже Linux. Стажировка часто включает:

- просмотр логов на сервере,
- SSH на dev/staging,
- базовые команды в CI.

Windows: используй **Git Bash**, **WSL** или терминал в VS Code / Cursor.

### Базовые команды

| Команда | Что делает | Пример |
|---------|------------|--------|
| `ls` | Список файлов | `ls -la` |
| `cd` | Сменить папку | `cd services/user` |
| `pwd` | Текущий путь | `pwd` |
| `mkdir` | Создать папку | `mkdir tests` |
| `rm` | Удалить | `rm file.py`, `rm -rf folder/` (осторожно!) |
| `cp` | Копировать | `cp .env.example .env` |
| `mv` | Переместить/переименовать | `mv old.py new.py` |
| `cat` | Вывести файл | `cat README.md` |
| `grep` | Поиск в тексте | `grep -r "OTPService" .` |
| `find` | Найти файлы | `find . -name "*.py"` |

### Pipes (`|`)

Передать вывод одной команды на вход другой:

```bash
docker compose logs user-service | grep OTP
cat models.py | grep ForeignKey
ps aux | grep python
```

### chmod (кратко)

Права на файлы: read / write / execute.

```bash
chmod +x script.sh    # сделать исполняемым
chmod 600 .env        # только владелец читает (для секретов)
```

### Просмотр логов — tail -f

```bash
tail -f /var/log/app.log           # следить за логом в реальном времени
docker compose logs -f user-service  # то же для Docker
```

В проекте OTP-коды смотри так: `docker compose logs -f user-service | grep OTP`.

### SSH (кратко)

**SSH** — удалённый вход на сервер:

```bash
ssh user@192.168.1.100
ssh -i ~/.ssh/id_rsa deploy@production.example.com
```

На стажировке: «зайди на staging, посмотри логи» — это SSH + `tail` / `docker logs`.

---

## 18. Тестирование (pytest)

### Зачем тесты

| Без тестов | С тестами |
|------------|-----------|
| Сломал login — узнал от пользователя | CI упал до merge |
| Боишься рефакторить | Меняешь код увереннее |
| «Работает у меня» | Воспроизводимая проверка |

На стажировке плюс: показываешь, что умеешь писать и запускать тесты.

### Unit vs Integration

| Тип | Что проверяет | Пример |
|-----|---------------|--------|
| **Unit** | Одна функция/класс изолированно | `compute_secret_santa_assignments()` |
| **Integration** | Несколько частей вместе | POST /auth/login/ → БД → JWT |

### pytest — основы

```python
def test_draw_produces_derangement():
    ids = [uuid.uuid4() for _ in range(5)]
    mapping = compute_secret_santa_assignments(ids)
    assert len(mapping) == 5
    for santa, recipient in mapping.items():
        assert santa != recipient
```

```bash
pytest                                    # все тесты
pytest services/events/events_app/tests/  # один модуль
pytest -v                                 # verbose
pytest -k "login"                         # фильтр по имени
```

### pytest-django

```python
@pytest.mark.django_db
def test_login(api_client, verified_user):
    response = api_client.post(
        "/api/auth/login/",
        {"phone": verified_user.phone, "password": "Password123!"},
        format="json",
    )
    assert response.status_code == 200
    assert "access" in response.data
```

`@pytest.mark.django_db` — разрешает доступ к тестовой БД.

Конфиг: `pytest.ini` в корне проекта.

### Fixtures

**Fixture** — подготовка данных для тестов:

```python
@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def verified_user(db):
    user = User.objects.create_user(phone="+79991112233", password="Password123!")
    user.is_verified = True
    user.save()
    return user
```

Fixtures переиспользуются — DRY в тестах.

### Примеры из проекта

| Файл | Что тестирует |
|------|---------------|
| `test_auth.py` | register + OTP cheat code, login |
| `test_draw.py` | derangement, минимум 2 участника |

Запуск через Docker:

```bash
docker compose exec user-service pytest users/tests/
docker compose exec events-service pytest events_app/tests/
```

### Почему это важно на стажировке

- Показываешь культуру качества
- Понимаешь, как проверить свой API без Postman
- На code review меньше вопросов «а ты проверил?»

---

## 19. CI/CD — что это и зачем

### CI — Continuous Integration

**Непрерывная интеграция** — каждый push/merge request автоматически проверяется:

```
git push → CI запускает lint + tests + build
         → ✅ можно мержить
         → ❌ автор чинит до merge
```

### CD — Continuous Delivery / Deployment

**Непрерывная доставка/деployment** — после успешного CI код автоматически (или одной кнопкой) попадает на staging/production.

```
CI passed → deploy на staging → (ручное OK) → deploy на production
```

### Этапы pipeline

| Этап | Что делает |
|------|------------|
| **lint** | ruff/flake8 — стиль кода |
| **test** | pytest |
| **build** | docker build образа |
| **deploy** | выкладка на сервер / Kubernetes |

### Пример GitLab CI (.gitlab-ci.yml)

```yaml
stages:
  - test
  - build

variables:
  DOCKER_DRIVER: overlay2

test:
  stage: test
  image: python:3.12
  script:
    - pip install -r requirements-base.txt
    - pytest services/user/users/tests/
    - pytest services/events/events_app/tests/

build:
  stage: build
  script:
    - docker compose build
  only:
    - main
```

В реальных компаниях pipeline сложнее (кеш, артефакты, deploy в K8s).

### Зачем компаниям CI/CD

| Проблема | Решение CI/CD |
|----------|---------------|
| «Забыл запустить тесты» | Тесты всегда при MR |
| Ручной деплой — ошибки | Автоматизация |
| Долгий feedback | Результат за минуты |

На стажировке достаточно понимать **концепцию** и уметь прочитать простой yaml.

---

## 20. SOLID, DRY, KISS — принципы чистого кода

### S — Single Responsibility (единственная ответственность)

**Один класс/модуль — одна задача.**

| Плохо | Хорошо |
|-------|--------|
| View и генерирует OTP, и пишет в БД, и шлёт SMS | `OTPService` — OTP, `RegistrationStore` — pending registration, `RegisterView` — HTTP |

В проекте: `draw.py` только считает пары; `EventDrawView` только HTTP + ORM.

### O — Open/Closed (открыт для расширения, закрыт для изменения)

Добавляй новое поведение **без** переписывания старого.

Пример: новый permission `IsOrganizerOrAbove` вместо if-ов в каждом view.

### L — Liskov Substitution

Подкласс должен работать вместо родителя без сюрпризов.

`JWTUserAuthentication` extends `JWTAuthentication` — DRF ожидает `get_user()`, мы его предоставляем.

### I — Interface Segregation

Не заставляй класс реализовывать ненужные методы.

Кастомные permissions маленькие — один метод `has_permission`.

### D — Dependency Inversion

Зависи от абстракций, не от деталей.

`UserServiceClient` скрывает HTTP — Events Service не знает URL и заголовки напрямую в каждом view.

### DRY — Don't Repeat Yourself

**Не повторяй код.**

| Повтор | Решение в проекте |
|--------|-------------------|
| JWT settings в 4 сервисах | `shared/django_utils.py` |
| Pydantic error response | `pydantic_error_response()` |
| OTP логика | `shared/otp.py` |

### KISS — Keep It Simple, Stupid

**Проще — лучше.**

Жеребьёвка — shuffle + проверка «никто сам себе» вместо тяжёлой математики. Работает для типичного числа участников.

Не усложняй архитектуру «на вырост» на стажировочном проекте.

---

## 21. Алгоритмы на собеседовании

### Чего ждать

| Уровень | Сложность | Примеры |
|---------|-----------|---------|
| Стажировка | Easy | two sum, valid parentheses, reverse string |
| Junior | Easy–Medium | group anagrams, binary search |
| Middle+ | Medium | sliding window, graphs |

На **Django-стажировку** алгоритмы — часть интервью, но не главная. Главное — Python + Django + SQL + проект.

### Big O (кратко)

**Big O** — как растёт время/память при увеличении данных.

| O | Название | Пример |
|---|----------|--------|
| O(1) | Константа | dict lookup |
| O(n) | Линейная | один цикл по списку |
| O(n log n) | | sorting |
| O(n²) | Квадратичная | вложенные циклы |

```python
# O(n) — один проход
if user_id in set(participant_ids):

# O(n²) — избегай на больших n
for a in ids:
    for b in ids:
        ...
```

### Частые паттерны

| Паттерн | Когда | Идея |
|---------|-------|------|
| **Hash map (dict/set)** | Быстрый поиск «видели ли» | O(1) lookup |
| **Two pointers** | Отсортированный массив, пары | левый + правый указатель |
| **Sorting** | Нужен порядок | sort + один проход |

### Пример: derangement в Secret Santa

**Derangement** — перестановка, где **ни один элемент не остаётся на своём месте**.

В игре: никто не дарит подарок **себе**.

```python
def compute_secret_santa_assignments(participant_ids, max_attempts=1000):
    ids = list(participant_ids)
    for _ in range(max_attempts):
        recipients = ids.copy()
        random.shuffle(recipients)
        if all(santa != recipient for santa, recipient in zip(ids, recipients)):
            return dict(zip(ids, recipients))
    raise DrawError("Failed to compute assignments.")
```

Это не «LeetCode Hard», но показывает **практическую задачу** в реальном проекте.

Сложность: в среднем O(n) на попытку; при малом n (игра друзей) достаточно.

### Как готовиться

1. **LeetCode / NeetCode** — Easy, 30–50 задач
2. **Повтори** dict, set, list comprehensions
3. **Объясняй вслух** — что делаешь и почему O(...)
4. **Свяжи с проектом** — «в draw.py я использовал shuffle и проверку derangement»

---

## 22. Чеклист готовности к стажировке

### Чеклист

#### Теория
- [ ] Понимаю клиент → HTTP → сервер → БД → ответ
- [ ] Знаю коды 200, 201, 400, 401, 403, 404
- [ ] Могу объяснить REST и эндпоинт (метод + путь)
- [ ] Понимаю JSON и зачем он в API

#### Python
- [ ] Уверенно использую list, dict, functions, classes
- [ ] Понимаю try/except и comprehensions
- [ ] Знаю, что такое venv и import

#### SQL и БД
- [ ] SELECT, INSERT, UPDATE, DELETE, WHERE
- [ ] PK, FK, JOIN (inner vs left — на словах)
- [ ] ACID и транзакции — базово
- [ ] Знаю, зачем PostgreSQL и миграции

#### Django / DRF
- [ ] models.py, views.py, urls.py, settings.py — роли файлов
- [ ] ORM: filter, get, create, ForeignKey
- [ ] Serializer, APIView, permissions, JWT
- [ ] Могу проследить запрос от urls до Response

#### Проект «Тайный Санта»
- [ ] Запускаю через `docker compose up --build`
- [ ] Прошёл сценарий: register → verify OTP → login → create event → draw
- [ ] Знаю, где OTP в логах и cheat code `000000`
- [ ] Понимаю, почему 4 сервиса и зачем Nginx

#### Git
- [ ] commit, branch, push, pull
- [ ] Понимаю Merge Request
- [ ] Знаю, зачем .gitignore

#### Docker
- [ ] image vs container
- [ ] docker compose up / down / logs
- [ ] .env и секреты не в Git

#### Практика
- [ ] Тестировал API в Postman с Bearer token
- [ ] Запускал pytest хотя бы раз
- [ ] Могу объяснить свой код на собеседовании

### Вопросы для самопроверки (20)

1. Чем клиент отличается от сервера?
2. Что такое эндпоинт? Приведи пример из проекта.
3. Зачем нужен порт 8080 и чем он отличается от 8001?
4. Чем POST отличается от GET?
5. Что вернёт сервер, если JWT протух или неверный?
6. Чем аутентификация отличается от авторизации?
7. Зачем хранить hash пароля, а не сам пароль?
8. Что такое access и refresh token?
9. Зачем Redis в нашем проекте?
10. Чем монолит отличается от микросервисов?
11. Зачем Nginx в docker-compose?
12. Что делает `python manage.py migrate`?
13. Чем `filter()` отличается от `get()`?
14. Что такое N+1 и как помогает `prefetch_related`?
15. Зачем `transaction.atomic()` при жеребьёвке?
16. Что делает Serializer в DRF?
17. Что такое `AllowAny` vs `IsAuthenticated`?
18. Чем Docker image отличается от container?
19. Что такое Merge Request?
20. Объясни, как работает `POST /api/events/{id}/draw/` — от Postman до записи в БД.

---

## 23. Словарь терминов

| Термин | Простыми словами |
|--------|------------------|
| **API** | Набор «ручек», к которым обращается клиент |
| **Endpoint (эндпоинт)** | Одна ручка: метод + путь, напр. `POST /api/users/auth/login/` |
| **Backend** | Серверная часть приложения |
| **Frontend** | То, что видит пользователь (сайт, приложение) |
| **REST** | Стиль API через HTTP-методы и JSON |
| **JSON** | Текстовый формат данных `{ "key": "value" }` |
| **HTTP** | Протокол запрос–ответ в вебе |
| **JWT** | Подписанный токен после логина (access + refresh) |
| **OTP** | Одноразовый код подтверждения (SMS) |
| **ORM** | Работа с БД через Python-классы |
| **Migration** | Файл изменения схемы БД |
| **PostgreSQL** | Реляционная база данных |
| **Redis** | Быстрое key-value хранилище в памяти |
| **Primary Key (PK)** | Уникальный ID строки в таблице |
| **Foreign Key (FK)** | Ссылка на строку другой таблицы |
| **JOIN** | Объединение таблиц в одном SQL-запросе |
| **Index** | Ускоритель поиска по столбцу |
| **Transaction** | Группа SQL-операций «всё или ничего» |
| **ACID** | Свойства надёжных транзакций |
| **Django** | Python-фреймворк для веб-серверов |
| **DRF** | Django REST Framework — JSON API |
| **Serializer** | Преобразование модель ↔ JSON |
| **View** | Код, обрабатывающий HTTP-запрос |
| **Middleware** | Прослойки обработки каждого запроса |
| **Permission** | Правило «кто может вызвать эндпоинт» |
| **Microservice** | Отдельный маленький сервер со своей задачей |
| **Monolith** | Одно приложение со всей логикой |
| **Gateway** | Единая точка входа (Nginx) |
| **Docker** | Платформа контейнеризации |
| **Container** | Запущенный изолированный экземпляр приложения |
| **Image** | Шаблон для создания контейнера |
| **Docker Compose** | Оркестрация нескольких контейнеров |
| **Volume** | Постоянное хранилище данных Docker |
| **Git** | Система контроля версий |
| **Branch** | Отдельная линия разработки |
| **Merge Request** | Запрос на слияние ветки в main |
| **CI/CD** | Автоматические проверки и деплой |
| **pytest** | Фреймворк тестирования Python |
| **Unit test** | Тест одной функции/модуля |
| **Integration test** | Тест нескольких компонентов вместе |
| **N+1** | Проблема лишних запросов к БД |
| **Derangement** | Перестановка без «фиксированных» элементов |
| **Bearer token** | JWT в заголовке Authorization |
| **Blacklist** | Список отозванных refresh-токенов |
| **Internal API** | Вызовы между сервисами с секретным токеном |
| **.env** | Файл переменных окружения (секреты) |
| **Big O** | Оценка сложности алгоритма |
| **SOLID / DRY / KISS** | Принципы чистого кода |

---

**Следующий шаг:** [PROJECT_WALKTHROUGH.md](PROJECT_WALKTHROUGH.md) — разбор нашего проекта по файлам и сценариям.
