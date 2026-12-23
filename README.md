# Habit Tracker API

Бэкенд-часть SPA веб-приложения для трекера полезных привычек.

## Функционал
- Создание, редактирование и удаление привычек (только своих).
- Просмотр публичных привычек.
- Валидация данных (время до 120 сек, периодичность от 1 до 7 дней, запрет на одновременное указание награды и связанной привычки).
- JWT-авторизация и регистрация пользователей.
- Интеграция с Telegram-ботом для отправки напоминаний по расписанию.
- Настроен CORS, пагинация (limit/offset), документация Swagger.

## Стек технологий
- Python 3.12
- Django 5.2, Django REST Framework
- PostgreSQL
- Redis, Celery, Celery Beat
- JWT (djangorestframework-simplejwt)
- drf-spectacular (Swagger)
- Docker, Docker Compose

## Структура проекта
- `habits/` — приложение для работы с привычками (модели, вьюхи, валидаторы, задачи Celery, сервис Telegram).
- `users/` — приложение для регистрации и аутентификации пользователей.
- `config/` — настройки проекта, маршруты, конфигурация Celery.

## Запуск через Docker Compose

1. Скопируйте `.env.template` в `.env` и заполните переменные:
   - `SECRET_KEY`
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD`
   - `REDIS_URL` — `redis://redis:6379/0`
   - `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
   - `DOCKER_HUB_USERNAME`

2. Соберите и запустите все сервисы одной командой:
   ```bash
   docker compose up --build
   ```
   
Создайте суперпользователя:

```bash
docker compose exec web python manage.py createsuperuser
```

Приложение доступно:

4. Приложение доступно:
   - [Swagger UI](http://127.0.0.1/api/docs/swagger/)
   - [ReDoc](http://127.0.0.1/api/docs/redoc/)
   - [Админка](http://127.0.0.1/admin/)

Остановить и удалить контейнеры:

```bash
docker compose down
```

## Локальный запуск (без Docker)

Создайте виртуальное окружение:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Настройте .env (DB_HOST=127.0.0.1, REDIS_URL=redis://127.0.0.1:6379/0).

Запустите PostgreSQL и Redis локально.

Выполните миграции:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Запустите Celery Worker, Beat и сервер (в отдельных терминалах):

```powershell
celery -A config worker -l info -P solo
celery -A config beat -l info
python manage.py runserver
```

## CI/CD и GitHub Actions

В проекте настроен пайплайн .github/workflows/ci-cd.yml:

1. lint — проверка кода flake8.
2. test — запуск тестов Django (в CI используется SQLite через ветку if 'test' in sys.argv в settings.py).
3. build — сборка Docker-образа и публикация в Docker Hub (elixlall/habit_tracker:latest).
4. deploy — деплой на удалённый сервер по SSH:
- переключение на ветку develop и git pull,
- docker compose pull,
- docker compose up -d --pull always --force-recreate,
- docker compose run --rm migrate.

## GitHub Secrets

В настройках репозитория (Settings → Secrets and variables → Actions) должны быть заданы:

| Secret | Значение |
|---|---|
| `SECRET_KEY` | секретный ключ Django |
| `DOCKER_HUB_USERNAME` | `elixlall` |
| `DOCKER_HUB_ACCESS_TOKEN` | Personal Access Token Docker Hub (Read & Write) |
| `SSH_KEY` | приватный SSH-ключ (содержимое `~/.ssh/id_ed25519`) |
| `SSH_USER` | `deploy` |
| `SERVER_IP` | `85.192.30.41` |
| `DEPLOY_DIR` | `/opt/habit_tracker` |

### Доступ к развёрнутому приложению

После успешного деплоя приложение доступно:

- [Swagger UI](http://85.192.30.41/api/docs/swagger/)
- [ReDoc](http://85.192.30.41/api/docs/redoc/)
- [Админка](http://85.192.30.41/admin/)

## Тестирование

```bash
docker compose exec web python manage.py test
```

или локально:

```powershell
python manage.py test
```

## Лицензия

MIT