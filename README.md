# Habit Tracker API

Бэкенд-часть SPA веб-приложения для трекера полезных привычек (по мотивам книги «Атомные привычки»).

## Функционал
- Создание, редактирование и удаление привычек (только своих).
- Просмотр публичных привычек.
- Валидация данных (время до 120 сек, периодичность от 1 до 7 дней, запрет на одновременное указание награды и связанной привычки).
- JWT-авторизация и регистрация пользователей.
- Интеграция с Telegram-ботом для отправки напоминаний по расписанию.
- Настроен CORS, пагинация (limit/offset), документация Swagger.

## Стек технологий
- Python 3.11
- Django 5.2, Django REST Framework
- PostgreSQL (psycopg2-binary)
- Celery, Redis (Memurai)
- JWT (djangorestframework-simplejwt)
- requests (для работы с Telegram API)
- drf-spectacular (Swagger)
- coverage (тесты)

## Структура проекта
- `habits/` — приложение для работы с привычками (модели, вьюхи, валидаторы, задачи Celery, сервис Telegram).
- `users/` — приложение для регистрации и аутентификации пользователей.
- `config/` — настройки проекта, маршруты, конфигурация Celery.

## Установка и запуск

1. Клонируйте репозиторий и перейдите в его папку:
   ```bash
   git clone https://github.com/Elix-a/habit_tracker.git
   cd habit_tracker
   
## Создайте и активируйте виртуальное окружение (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

##  Установите зависимости:

```powershell
pip install -r requirements.txt
```

## Создайте файл .env по примеру .env.template и заполните переменные:

TELEGRAM_BOT_TOKEN — токен вашего бота

TELEGRAM_CHAT_ID — ID чата для тестов

DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT — параметры PostgreSQL

## Примените миграции и создайте суперпользователя:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

## Запустите Redis (Memurai) и Celery:

Worker: celery -A config worker -l info -P solo

Beat: celery -A config beat -l info

## Запустите сервер:

```powershell
python manage.py runserver
```

## Документация
- [Swagger UI](http://127.0.0.1:8000/api/docs/swagger/)
- [ReDoc](http://127.0.0.1:8000/api/docs/redoc/)

## Тестирование
Проект покрыт тестами (покрытие 100%).
Запуск тестов:

```powershell
coverage run --source='.' manage.py test
coverage report
```

### Лицензия

#### MIT