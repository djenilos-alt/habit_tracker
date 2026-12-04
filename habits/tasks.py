import logging

from celery import shared_task
from django.utils import timezone
from requests.exceptions import RequestException

from habits.models import Habit
from habits.services import send_telegram_message
from users.models import User

logger = logging.getLogger(__name__)


@shared_task
def send_habit_reminder(user_id, message):
    """Отправляет напоминание о привычке в Telegram."""

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return "Пользователь не найден."

    if not user.telegram_chat_id:
        return "У пользователя не указан Telegram Chat ID."

    send_telegram_message(
        chat_id=user.telegram_chat_id,
        message=message,
    )

    return "Напоминание отправлено."


@shared_task
def send_due_habit_reminders():
    """Проверяет привычки и отправляет напоминания по расписанию."""

    now = timezone.localtime(timezone.now())
    today = now.date()

    habits = Habit.objects.select_related("user").filter(
        is_pleasant=False,
        user__telegram_chat_id__isnull=False,
    ).exclude(user__telegram_chat_id="")

    sent_count = 0

    for habit in habits:
        habit_created_date = timezone.localtime(
            habit.created_at
        ).date()

        days_since_creation = (today - habit_created_date).days

        if days_since_creation < 0:
            continue

        if days_since_creation % habit.periodicity != 0:
            continue

        if habit.time > now.time():
            continue

        if habit.last_notified_at:
            last_notified_date = timezone.localtime(
                habit.last_notified_at
            ).date()

            if last_notified_date == today:
                continue

        message = (
            f"Напоминание о привычке: {habit.action}\n"
            f"Место: {habit.place}\n"
            f"Время: {habit.time.strftime('%H:%M')}"
        )

        try:
            send_telegram_message(
                chat_id=habit.user.telegram_chat_id,
                message=message,
            )

            habit.last_notified_at = now
            habit.save(update_fields=("last_notified_at",))

            sent_count += 1

        except (RequestException, ValueError) as error:
            logger.error(
                "Не удалось отправить напоминание для привычки %s: %s",
                habit.pk,
                error,
            )

    return f"Отправлено напоминаний: {sent_count}"
