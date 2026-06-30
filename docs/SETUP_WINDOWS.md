# Установка на Windows (Docker + WSL)

Если Docker Desktop показывает **Virtualization support not detected** или **Engine stopped** — следуй этому гайду.

## Быстрый путь

### Шаг 1 — WSL2 (один раз)

**Важно:** используй **PowerShell (64-bit)**, не «PowerShell (x86)».  
Меню Пуск → `PowerShell` → правый клик → **Запуск от имени администратора**.

Если `wsl --install` пишет «команда не найдена» — это нормально **до** включения компонентов Windows.

1. Выполни:

```powershell
cd d:\testovoe\secret_santa
Set-ExecutionPolicy -Scope Process Bypass -Force
.\scripts\setup_wsl.ps1
```

2. **Перезагрузи компьютер**

3. После перезагрузки (снова Admin PowerShell):

```powershell
cd d:\testovoe\secret_santa
.\scripts\setup_wsl_after_reboot.ps1
```

Если `wsl` всё ещё нет:

```powershell
winget install Microsoft.WSL
```

Или: Microsoft Store → «Windows Subsystem for Linux».

### Шаг 2 — Docker Desktop

1. Запусти **Docker Desktop** из меню Пуск
2. **Settings → General → Use the WSL 2 based engine** ✅
3. Дождись **Engine running** (зелёный индикатор)

### Шаг 3 — Проект

```powershell
cd d:\testovoe\secret_santa
docker compose up --build
```

API: http://localhost:8080

### Шаг 4 — Тесты

```powershell
# Без Docker (всегда работает)
py -3 scripts\run_local_tests.py

# Полный тест с Docker
py -3 scripts\test_api_integration.py

# Всё сразу
.\scripts\run_all_tests.ps1
```

---

## Проверка виртуализации

**Диспетчер задач → Производительность → ЦП → «Виртуализация: Включено»**

Если **Отключено** — зайди в BIOS (F2/Del на Asus) → включи **SVM Mode** (AMD) или **Intel VT-x**.

---

## Тестовые данные

| Что | Значение |
|-----|----------|
| Суперадмин | `+79990000000` / `SuperAdmin123!` |
| OTP (тест) | `000000` |

---

## Если Docker невозможен

Для сдачи ТЗ достаточно:
- `py -3 scripts\run_local_tests.py` — 4 теста ✅
- README + Postman-сценарий из `docs/PROJECT_WALKTHROUGH.md`
