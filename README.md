Habit Tracker

REST API для создания и отслеживания привычек на основе принципов книги Джеймса Клира «Атомные привычки».

Возможности

Регистрация пользователей и JWT-аутентификация.

Создание, просмотр, изменение и удаление привычек.

Просмотр публичных привычек других пользователей.

Проверка правил создания и изменения привычек.

Пагинация списка привычек.

Напоминания о привычках через Telegram.

Автоматическая отправка напоминаний с помощью Celery и Celery Beat.

Документация API через Swagger и ReDoc.

Технологии

Python 3.13

Django 6.1

Django REST Framework

PostgreSQL

Celery

Redis (Memurai на Windows)

Telegram Bot API

Simple JWT

drf-spectacular

Poetry

Установка

Клонируйте репозиторий:

git clone https://github.com/djenilos-alt/habit_tracker.git
cd habit_tracker

Установите зависимости:

poetry install

Создайте файл .env на основе .env.template и заполните необходимые переменные:

DJANGO_SECRET_KEY=
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=habit_tracker
DB_USER=postgres
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5432

TELEGRAM_BOT_TOKEN=
REDIS_URL=redis://localhost:6379/0

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

Создайте базу данных PostgreSQL с именем habit_tracker.

Примените миграции:

poetry run python manage.py migrate

Создайте администратора:

poetry run python manage.py createsuperuser

Запуск приложения

Запустите Django:

poetry run python manage.py runserver

Для работы напоминаний запустите Redis (или Memurai) и Celery Worker:

poetry run celery -A config worker --loglevel=info --pool=solo

В отдельном терминале запустите Celery Beat:

poetry run celery -A config beat --loglevel=info

API и документация

Регистрация: /api/users/register/

Авторизация: /api/users/login/

Обновление токена: /api/users/token/refresh/

Профиль пользователя: /api/users/profile/

Привычки: /api/habits/

Публичные привычки: /api/habits/public/

Swagger: /api/docs/

ReDoc: /api/redoc/

OpenAPI Schema: /api/schema/

Тестирование

Запуск тестов:

poetry run python manage.py test

Проверка покрытия:

poetry run coverage run manage.py test
poetry run coverage report -m

Текущее покрытие кода: 91%.

Правила привычек

Время выполнения привычки не должно превышать 120 секунд.

Периодичность составляет от 1 до 7 дней.

Нельзя одновременно указывать вознаграждение и связанную привычку.

Приятная привычка не может иметь вознаграждение или связанную привычку.

Связанная привычка должна быть приятной.

Пользователь может связывать привычки только со своими привычками.

Напоминания отправляются для обычных привычек с учётом времени и периодичности.