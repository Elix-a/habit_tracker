from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from habits.models import Habit
from unittest.mock import patch
from datetime import datetime, time
from django.utils import timezone
import os
import requests
from rest_framework import serializers  # <-- Добавили импорт

User = get_user_model()


class HabitTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.other_user = User.objects.create_user(username='otheruser', password='otherpassword')
        self.client.force_authenticate(user=self.user)

        self.habit = Habit.objects.create(
            user=self.user, place='Дом', time='12:00:00', action='Выпить воды', periodicity=1, duration=60
        )

    def test_habit_str(self):
        """Тест метода __str__ модели."""
        expected_str = f'{self.user} будет Выпить воды в 12:00:00 в Дом'
        self.assertEqual(str(self.habit), expected_str)

    def test_create_habit(self):
        """Тест создания привычки."""
        data = {"place": "Работа", "time": "15:00:00", "action": "Сделать зарядку", "periodicity": 2, "duration": 120}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 2)
        self.assertEqual(response.data['user'], self.user.id)

    def test_list_own_habits(self):
        """Тест получения только своих привычек."""
        response = self.client.get('/api/habits/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.habit.id)

    def test_update_habit(self):
        """Тест обновления привычки."""
        data = {"action": "Выпить много воды"}
        response = self.client.patch(f'/api/habits/{self.habit.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, "Выпить много воды")

    def test_delete_habit(self):
        """Тест удаления привычки."""
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 0)

    def test_cannot_view_others_habit(self):
        """Тест: пользователь не может видеть чужие привычки."""
        other_habit = Habit.objects.create(user=self.other_user, place='Улица', time='18:00:00', action='Бег',
                                           duration=100)
        response = self.client.get(f'/api/habits/{other_habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_public_habits_list(self):
        """Тест списка публичных привычек."""
        self.habit.is_public = True
        self.habit.save()
        response = self.client.get('/api/habits/public/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_validation_reward_and_related(self):
        """Нельзя одновременно reward и related_habit."""
        pleasant_habit = Habit.objects.create(user=self.user, place='Дом', time='10:00:00', action='Поесть',
                                              is_pleasant=True, duration=60)
        data = {"place": "Дом", "time": "11:00:00", "action": "Тест", "duration": 60, "reward": "Конфета",
                "related_habit": pleasant_habit.id}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_duration_max(self):
        """Время выполнения не больше 120 секунд."""
        data = {"place": "Дом", "time": "11:00:00", "action": "Тест", "duration": 121}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_pleasant_habit_with_reward(self):
        """У приятной привычки не может быть награды."""
        data = {"place": "Дом", "time": "11:00:00", "action": "Тест", "duration": 60, "is_pleasant": True,
                "reward": "Конфета"}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_pleasant_habit_with_related(self):
        """У приятной привычки не может быть связанной привычки."""
        related = Habit.objects.create(user=self.user, place='Дом', time='10:00:00', action='Поесть', is_pleasant=True,
                                       duration=60)
        data = {
            "place": "Дом", "time": "11:00:00", "action": "Тест", "duration": 60,
            "is_pleasant": True, "related_habit": related.id
        }
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_related_not_pleasant(self):
        """В связанные можно добавлять только приятные привычки (через API)."""
        not_pleasant = Habit.objects.create(user=self.user, place='Дом', time='10:00:00', action='Поесть',
                                            is_pleasant=False, duration=60)
        data = {"place": "Дом", "time": "11:00:00", "action": "Тест", "duration": 60, "related_habit": not_pleasant.id}
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_related_not_pleasant_direct(self):
        """Прямой тест валидатора, чтобы покрыть строку 33 (обход limit_choices_to)."""
        from habits.validators import validate_related_habit_is_pleasant

        class MockHabit:
            is_pleasant = False

        data = {'related_habit': MockHabit()}

        with self.assertRaises(serializers.ValidationError):
            validate_related_habit_is_pleasant(data)

    def test_validation_valid_related_habit(self):
        """УСПЕШНЫЙ ТЕСТ: правильная связанная привычка без награды проходит валидацию."""
        pleasant_habit = Habit.objects.create(
            user=self.user, place='Дом', time='10:00:00', action='Поесть', is_pleasant=True, duration=60
        )
        data = {
            "place": "Дом",
            "time": "11:00:00",
            "action": "Тест",
            "duration": 60,
            "related_habit": pleasant_habit.id
        }
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_validation_valid_pleasant_habit(self):
        """УСПЕШНЫЙ ТЕСТ: приятная привычка без награды и без связанной проходит валидацию."""
        data = {
            "place": "Дом",
            "time": "11:00:00",
            "action": "Отдохнуть",
            "duration": 60,
            "is_pleasant": True
        }
        response = self.client.post('/api/habits/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class UserRegistrationTestCase(APITestCase):
    def test_user_registration(self):
        data = {"username": "newuser", "email": "new@example.com", "password": "newpassword123"}
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

    def test_user_registration_duplicate_email(self):
        User.objects.create_user(username='existing', email='dup@example.com', password='pwd')
        data = {"username": "newuser", "email": "dup@example.com", "password": "pwd"}
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class CeleryTasksTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='celeryuser', password='password123')
        self.habit = Habit.objects.create(user=self.user, place='Дом', time=time(12, 0), action='Тест Celery',
                                          duration=60)

    @patch('habits.services.requests.post')
    def test_send_telegram_message_success(self, mock_post):
        mock_post.return_value.status_code = 200
        from habits.services import send_telegram_message
        result = send_telegram_message('12345', 'Test text')
        self.assertTrue(result)
        mock_post.assert_called_once()

    @patch('habits.services.requests.post')
    def test_send_telegram_message_fail(self, mock_post):
        mock_post.side_effect = requests.exceptions.ConnectionError('Connection error')
        from habits.services import send_telegram_message
        result = send_telegram_message('12345', 'Test text')
        self.assertFalse(result)

    @patch('habits.services.settings.TELEGRAM_BOT_TOKEN', None)
    def test_send_telegram_message_no_token(self):
        from habits.services import send_telegram_message
        result = send_telegram_message('12345', 'Test text')
        self.assertFalse(result)

    @patch('habits.tasks.send_telegram_message')
    @patch('habits.tasks.timezone.now')
    def test_send_habit_reminders(self, mock_now, mock_send_message):
        mock_now.return_value = timezone.make_aware(datetime(2026, 12, 11, 12, 0))
        mock_send_message.return_value = True
        from habits.tasks import send_habit_reminders
        with patch.dict('os.environ', {'TELEGRAM_CHAT_ID': '12345'}):
            result = send_habit_reminders()
            self.assertIn('Обработано привычек: 1', result)
            self.assertIn('Отправлено сообщений: 1', result)
            mock_send_message.assert_called_once()

    @patch('habits.tasks.os.getenv', return_value=None)
    @patch('habits.tasks.timezone.now')
    def test_send_habit_reminders_no_chat_id(self, mock_now, mock_getenv):
        mock_now.return_value = timezone.make_aware(datetime(2026, 12, 11, 12, 0))
        from habits.tasks import send_habit_reminders
        result = send_habit_reminders()
        self.assertIn('Обработано привычек: 1', result)
        self.assertIn('Отправлено сообщений: 0', result)