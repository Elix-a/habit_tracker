from celery import shared_task
from django.utils import timezone
import os
from .models import Habit
from .services import send_telegram_message


@shared_task
def send_habit_reminders():
    """Проверяет привычки и отправляет напоминания в Telegram."""
    # Получаем текущее время с учетом часового пояса (Москва)
    now = timezone.localtime(timezone.now())
    current_hour = now.hour
    current_minute = now.minute

    # Берем привычки, время которых совпадает с текущей минутой
    habits = Habit.objects.filter(
        time__hour=current_hour,
        time__minute=current_minute
    )

    count = 0
    for habit in habits:
        chat_id = os.getenv('TELEGRAM_CHAT_ID')

        if not chat_id:
            print("ОШИБКА: TELEGRAM_CHAT_ID не найден в .env")
            continue

        message = (
            f"🔔 <b>Напоминание о привычке!</b>\n\n"
            f"Действие: {habit.action}\n"
            f"Место: {habit.place}\n"
            f"Время: {habit.time.strftime('%H:%M')}\n\n"
            f"Не забудьте вознаградить себя!"
        )

        if send_telegram_message(chat_id, message):
            count += 1

    return f"Обработано привычек: {habits.count()}. Отправлено сообщений: {count}"
