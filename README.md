# Task Tracker API

RESTful API для управления личными задачами с полной изоляцией данных пользователей, аутентификацией через JWT и безопасным хранением паролей.

## 🛠 Стек технологий
- **Python 3.12+**
- **FastAPI** – асинхронный веб-фреймворк
- **SQLAlchemy 2.0 (async)** + **asyncpg** – работа с базой данных
- **PostgreSQL** – основное хранилище данных
- **Argon2id** – хеширование паролей (победитель Password Hashing Competition, устойчив к GPU-атакам)
- **PyJWT** – генерация и валидация токенов доступа
- **Pytest** + **httpx** – автоматизированное тестирование API

## 🚀 Быстрый старт

### 1. Окружение и зависимости
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


