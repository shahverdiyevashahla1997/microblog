# Корпоративный сервис микроблогов

Бэкенд корпоративного сервиса микроблогов (аналог Twitter), реализованный на FastAPI, PostgreSQL и Docker Compose.

## Функциональность

- Создание и удаление твитов с изображениями
- Лайки и отмена лайков
- Подписка на пользователей и отписка
- Лента твитов от подписок с сортировкой по популярности
- Просмотр собственного и чужих профилей
- Загрузка медиафайлов

## Технологии

| Компонент | Технология |
|---|---|
| Веб-фреймворк | FastAPI |
| ORM | SQLAlchemy 2.0 |
| База данных | PostgreSQL 15 |
| Миграции | Alembic |
| Контейнеризация | Docker / Docker Compose |
| Тестирование | pytest + httpx |
| Линтинг | flake8, mypy |

## Запуск проекта

### Требования

- Docker Desktop с Docker Compose
- Git (если проект клонируется из репозитория)

### Настройка переменных окружения

Перейдите в каталог `microblog` и создайте `.env` на основе примера:

```powershell
Copy-Item .env.example .env
```

Откройте `.env` и задайте собственный пароль PostgreSQL вместо `change_me`.

### Запуск через Docker Compose

Из каталога `microblog` выполните:

```bash
docker compose up -d --build
```

После запуска:

- API: http://localhost:8001
- Swagger UI: http://localhost:8001/docs
- PostgreSQL: localhost:5432

### Остановка

```bash
docker compose down
```

Чтобы остановить контейнеры и удалить данные базы данных:

```bash
docker compose down -v
```

**Внимание:** команда `down -v` удаляет Docker volumes, включая данные PostgreSQL.

Данные PostgreSQL хранятся в Docker volume `pg_data` и сохраняются после обычной остановки контейнеров.

## Тестовые данные

После запуска приложения заполните базу тестовыми данными:

```bash
docker compose exec web python scripts/seed.py
```

Скрипт создаёт демонстрационных пользователей:

| Пользователь | api-key |
|---|---|
| Alice | `test` |
| Bob | `test2` |
| Charlie | `test3` |
| Diana | `test4` |

Подписки: Bob → Alice, Charlie → Alice, Alice → Diana.

**Важно:** указанные API-ключи предназначены только для локальной демонстрации и тестирования. Не используйте их в production.

## API

Все эндпоинты требуют HTTP-заголовок `api-key`.

| Метод | URL | Описание |
|---|---|---|
| POST | `/api/tweets` | Создать твит |
| DELETE | `/api/tweets/{id}` | Удалить свой твит |
| GET | `/api/tweets` | Получить ленту твитов |
| POST | `/api/tweets/{id}/likes` | Поставить лайк |
| DELETE | `/api/tweets/{id}/likes` | Убрать лайк |
| POST | `/api/users/{id}/follow` | Подписаться на пользователя |
| DELETE | `/api/users/{id}/follow` | Отписаться от пользователя |
| GET | `/api/users/me` | Получить свой профиль |
| GET | `/api/users/{id}` | Получить профиль пользователя |
| POST | `/api/medias` | Загрузить изображение |

Полная интерактивная документация API доступна по адресу http://localhost:8001/docs.

## Тестирование

### Через Docker Compose

Из каталога `microblog` выполните:

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

### Локально

Для локального запуска тестов необходима тестовая PostgreSQL на `localhost:5433` и установленное окружение проекта.

```bash
pytest app/tests/ -v
```

## Линтинг

Из каталога `microblog`:

```bash
flake8 app/
mypy app/
```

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
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── models.py
│   ├── schemas.py
│   └── services.py
├── frontend/
│   └── dist/
├── scripts/
│   └── seed.py
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── docker-compose.test.yml
├── Dockerfile
├── requirements.txt
└── README.md
```
