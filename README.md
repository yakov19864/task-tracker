# Task Tracker API

RESTful API для управления личными задачами с полной изоляцией данных пользователей, аутентификацией через JWT и безопасным хранением паролей.

## Стек технологий
- Python 3.12+
- FastAPI - асинхронный веб-фреймворк
- SQLAlchemy 2.0 (async) + asyncpg - работа с базой данных
- PostgreSQL - основное хранилище данных
- Argon2id - хеширование паролей (победитель Password Hashing Competition)
- PyJWT - генерация и валидация токенов доступа
- Pytest + httpx - автоматизированное тестирование API

## Быстрый старт

### 1. Окружение и зависимости
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

### 2. Настройка базы данных
createdb task_tracker_db
createdb task_tracker_db_test

### 3. Конфигурация
cp .env.example .env
# Отредактируй .env: укажи DATABASE_URL и SECRET_KEY

### 4. Запуск
uvicorn app.main:app --reload
Swagger: http://localhost:8000/docs

## Тестирование
pytest -v

## Архитектура
- app/main.py - точка входа, lifespan, регистрация роутеров
- app/routers/ - маршруты (auth, users, tasks)
- app/models/ - SQLAlchemy ORM-модели (User, Task)
- app/schemas/ - Pydantic-схемы для валидации
- app/security.py - хеширование Argon2id + JWT
- app/dependencies.py - зависимость get_current_user
- app/database.py - async engine, сессии, init_db
- app/config.py - Pydantic Settings из .env

## API
- POST /auth/register - Регистрация (201/409)
- POST /auth/login - Вход, выдача JWT (200/401)
- GET /users/me - Профиль текущего пользователя
- POST /tasks - Создать задачу (201)
- GET /tasks - Список своих задач
- GET /tasks/{id} - Одна задача
- PATCH /tasks/{id} - Частичное обновление
- DELETE /tasks/{id} - Удаление (204)

## Безопасность
- Пароли: Argon2id (устойчив к GPU-атакам)
- JWT: содержит только sub и exp, алгоритм HS256 задан сервером (защита от alg=none)
- Изоляция данных: все запросы к задачам фильтруются по owner_id - чужая задача даёт 404 (защита от IDOR)

## Политика использования ИИ
Генеративные модели использовались как справочный инструмент для объяснения концепций асинхронного тестирования SQLAlchemy, рефакторинга и поиска оптимальных паттернов валидации. Весь код проверен, осмыслен и адаптирован под требования задания. Студент полностью понимает механизмы хеширования паролей, формирования JWT и проверки прав доступа.
