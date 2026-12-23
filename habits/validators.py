from rest_framework import serializers


def validate_related_habit_and_reward(data):
    """
    Исключить одновременный выбор связанной привычки и указания вознаграждения.
    """
    if data.get('related_habit') and data.get('reward'):
        raise serializers.ValidationError(
            "Нельзя одновременно указывать связанную привычку и вознаграждение."
        )
    return data


def validate_pleasant_habit(data):
    """
    У приятной привычки не может быть вознаграждения или связанной привычки.
    """
    if data.get('is_pleasant'):
        if data.get('reward') or data.get('related_habit'):
            raise serializers.ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )
    return data


def validate_related_habit_is_pleasant(data):
    """
    В связанные привычки могут попадать только привычки с признаком приятной.
    """
    related_habit = data.get('related_habit')
    if related_habit and not related_habit.is_pleasant:
        raise serializers.ValidationError(
            "В качестве связанной привычки можно выбрать только приятную привычку."
        )
    return data
