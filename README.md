# Expense Tracker

Учёт личных финансов: доходы, расходы, аналитика по категориям и месяцам.

> Автор проекта: **htmfff**

## Возможности

- Регистрация и вход по JWT (пароли — PBKDF2-SHA256)
- Категории расходов и доходов по умолчанию (создаются при регистрации)
- Добавление, удаление операций, фильтр по категории
- Сводка: общий расход/доход/баланс, разбивка по категориям, динамика по месяцам
- SPA на нативном JS + Chart.js

## Стек

Python 3.12 · FastAPI · SQLAlchemy · SQLite · PyJWT · Chart.js

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app
```

Открывай http://localhost:8000

## Конфигурация (.env)

```
DATABASE_URL=sqlite:///./data/expenses.db
SECRET_KEY=смени-в-продакшене
ACCESS_TOKEN_EXPIRE_HOURS=24
```

## API

Документация: http://localhost:8000/docs

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/register` | регистрация, возвращает JWT |
| POST | `/api/auth/login` | вход, возвращает JWT |
| POST | `/api/categories` | создать категорию |
| GET | `/api/categories` | мои категории |
| POST | `/api/transactions` | добавить операцию |
| GET | `/api/transactions` | список операций |
| DELETE | `/api/transactions/{id}` | удалить операцию |
| GET | `/api/summary` | сводная статистика |

Все endpoints, кроме `register`/`login`, требуют заголовок `Authorization: Bearer <token>`.

## Docker

```bash
docker compose up --build
```

## Тесты

```bash
pip install -r requirements-dev.txt
pytest
```