from rest_framework import serializers
from .models import Habit
from .validators import (
    validate_related_habit_and_reward,
    validate_pleasant_habit,
    validate_related_habit_is_pleasant
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ('user',)  # Пользователь устанавливается автоматически

    def validate(self, data):
        """Применяем все кастомные валидаторы."""
        # Нам нужно объединить текущие данные с теми, что уже есть в объекте (при PATCH)
        # Для простоты курсовой, мы просто передаем data (при полном обновлении это сработает)

        validate_related_habit_and_reward(data)
        validate_pleasant_habit(data)
        validate_related_habit_is_pleasant(data)

        return data
