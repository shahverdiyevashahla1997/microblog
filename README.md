# Корпоративный сервис микроблогов

Backend-приложение для корпоративного сервиса микроблогов (аналог Twitter), реализованное на **FastAPI**, **PostgreSQL** и **Docker Compose**.

## Функциональность

- Создание и удаление твитов.
- Редактирование твитов.
- Загрузка изображений.
- Лайки и отмена лайков.
- Подписка и отписка на пользователей.
- Лента публикаций пользователей, на которых оформлена подписка.
- Просмотр собственного и чужих профилей.
- Редактирование профиля пользователя.
- Авторизация с помощью API Key.
- Работа с базой данных PostgreSQL.
- Миграции базы данных с помощью Alembic.

## Технологический стек

| Технология | Назначение |
|---|---|
| Python 3.11 | Основной язык |
| FastAPI | REST API |
| PostgreSQL 15 | База данных |
| SQLAlchemy 2 | ORM |
| Alembic | Миграции БД |
| Pydantic | Валидация данных |
| Docker | Контейнеризация |
| Docker Compose | Управление сервисами |
| Pytest | Автоматическое тестирование |
| HTTPX | Тестирование API |
| Ruff | Проверка и форматирование кода |
| Git | Контроль версий |

## Структура проекта

```text
microblog/
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_follows.py
│   │   ├── test_likes.py
│   │   ├── test_media.py
│   │   ├── test_tweets.py
│   │   └── test_users.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── services.py
├── scripts/
│   └── seed.py
├── .env.example
├── .gitignore
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── docker-compose.test.yml
├── mypy.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/shahverdiyevashahla1997/microblog.git
cd microblog
```

### 2. Создание файла окружения

Скопируйте пример конфигурации:

```bash
cp .env.example .env
```

При необходимости измените значения переменных окружения.

Пример `.env.example`:

```env
POSTGRES_USER=user
POSTGRES_PASSWORD=change_me
POSTGRES_DB=microblog
```

Не добавляйте настоящий файл `.env` в GitHub.

### 3. Запуск через Docker Compose

```bash
docker compose up -d --build
```

Проверить запущенные контейнеры:

```bash
docker compose ps
```

### 4. Документация API

После запуска приложения Swagger UI доступен по адресу:

http://localhost:8001/docs

ReDoc:

http://localhost:8001/redoc

## Авторизация

Для авторизации используется API Key.

Ключ передаётся в HTTP-заголовке:

```http
api-key: test
```

Для демонстрации предусмотрены тестовые пользователи:

| Пользователь | API Key |
|---|---|
| Alice | `test` |
| Bob | `test2` |
| Charlie | `test3` |
| Diana | `test4` |

Эти ключи предназначены исключительно для локального демонстрационного запуска.

## Основные API endpoints

### Твиты

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/tweets` | Создание твита |
| GET | `/tweets` | Получение ленты |
| PATCH | `/tweets` | Редактирование твита |
| DELETE | `/tweets/{tweet_id}` | Удаление твита |

### Лайки

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/tweets/{tweet_id}/likes` | Поставить лайк |
| DELETE | `/tweets/{tweet_id}/likes` | Удалить лайк |

### Подписки

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/users/{user_id}/follow` | Подписаться |
| DELETE | `/users/{user_id}/follow` | Отписаться |

### Пользователи

| Метод | Endpoint | Описание |
|---|---|---|
| GET | `/users/me` | Получить свой профиль |
| GET | `/users/{user_id}` | Получить профиль пользователя |
| PUT | `/me` | Редактировать свой профиль |

### Медиафайлы

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/medias` | Загрузить изображение |

Фактические URL API зависят от префиксов маршрутизаторов, настроенных в приложении.

## Тестирование

Для запуска автоматических тестов локально:

```bash
pytest -v
```

Для запуска тестов в Docker:

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

В проекте реализованы тесты для:

- Пользователей и профилей.
- Твитов.
- Лайков.
- Подписок.
- Загрузки медиафайлов.

**Текущий результат: 31 успешно пройденный тест.**

## Проверка качества кода

В проекте используется Ruff.

Проверка кода:

```bash
python -m ruff check .
```

Автоматическое форматирование:

```bash
python -m ruff format app
```

Конфигурация Ruff находится в `pyproject.toml`.

## Миграции базы данных

Применить миграции:

```bash
alembic upgrade head
```

Проверить текущую версию миграции:

```bash
alembic current
```

## Заполнение тестовыми данными

Для заполнения базы демонстрационными пользователями используется скрипт:

```bash
python scripts/seed.py
```

## Автор проекта

**Shahla Shahverdiyeva**

GitHub: https://github.com/shahverdiyevashahla1997

---

Проект разработан в рамках обучения Python-разработке и предназначен для демонстрации навыков создания REST API, работы с базами данных, Docker, тестирования и организации backend-приложений.
