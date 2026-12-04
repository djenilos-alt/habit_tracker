import requests
from django.conf import settings


def send_telegram_message(chat_id, message):
    """Отправляет сообщение пользователю в Telegram."""

    token = settings.TELEGRAM_BOT_TOKEN

    if not token:
        raise ValueError("Telegram BOT TOKEN не настроен.")

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": chat_id,
            "text": message,
        },
        timeout=10,
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise ValueError("Не удалось отправить сообщение в Telegram.")

    return result
