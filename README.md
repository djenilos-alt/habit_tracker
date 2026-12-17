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

Redis

Nginx

Gunicorn

Telegram Bot API

Simple JWT

drf-spectacular

Poetry

Docker и Docker Compose

GitHub Actions

Yandex Cloud

Запуск через Docker Compose

1. Клонирование репозитория

git clone https://github.com/djenilos-alt/habit_tracker.git
cd habit_tracker

2. Настройка окружения

Создайте файл .env на основе .env.template и заполните необходимые переменные.

Для Docker Compose укажите:

DB_HOST=db
DB_PORT=5432
REDIS_URL=redis://redis:6379/0
NGINX_PORT=8080

Также необходимо задать остальные параметры подключения к базе данных, Django и Telegram.

3. Запуск приложения

docker compose up -d --build

Команда запускает следующие сервисы:

Django + Gunicorn

PostgreSQL

Redis

Celery Worker

Celery Beat

Nginx

4. Проверка контейнеров

docker compose ps

Просмотр логов:

docker compose logs -f

Остановка сервисов:

docker compose down

Данные PostgreSQL и Redis сохраняются в Docker volumes.

Доступ к приложению

При локальном запуске через Docker Compose:

API: http://localhost:8080/api/

Swagger: http://localhost:8080/api/docs/

ReDoc: http://localhost:8080/api/redoc/

OpenAPI Schema: http://localhost:8080/api/schema/

CI/CD

В проекте настроен GitHub Actions workflow .github/workflows/ci-cd.yml.

При push в ветку homework/cicd выполняются:

Установка зависимостей.

Запуск Django-тестов.

Проверка кода с помощью Flake8.

Сборка Docker-образа.

Автоматическое развёртывание приложения на виртуальной машине Yandex Cloud после успешного прохождения проверок.

Для Pull Request в ветку develop выполняются проверки качества кода и сборка Docker-образа.

GitHub Secrets

Для автоматического развёртывания настроены следующие секреты репозитория:

DEPLOY_HOST — IP-адрес виртуальной машины.

DEPLOY_USER — пользователь для SSH-подключения.

DEPLOY_SSH_KEY — приватный SSH-ключ для подключения.

Секретные данные не хранятся в репозитории.

Развёртывание

Приложение развёрнуто на виртуальной машине Yandex Cloud с использованием Docker Compose.

После успешного прохождения CI/CD workflow приложение автоматически обновляется на сервере.

Документация развёрнутого API:

http://153.51.164.4/api/docs/

Ручная установка без Docker

1. Установка зависимостей

poetry install

2. Настройка окружения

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

3. Миграции и администратор

poetry run python manage.py migrate
poetry run python manage.py createsuperuser

4. Запуск Django

poetry run python manage.py runserver

Для работы напоминаний запустите Redis (или Memurai) и Celery Worker:

poetry run celery -A config worker --loglevel=info --pool=solo

В отдельном терминале запустите Celery Beat:

poetry run celery -A config beat --loglevel=info

API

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