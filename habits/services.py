import os
import requests
from django.conf import settings


def send_telegram_message(chat_id, text):
    """
    Отправляет сообщение в Telegram по chat_id.
    """
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        print("ОШИБКА: TELEGRAM_BOT_TOKEN не задан в .env")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'HTML'
    }

    try:
        response = requests.post(url, data=payload)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при отправке сообщения в Telegram: {e}")
        return False