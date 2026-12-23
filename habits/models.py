from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Habit(models.Model):
    """Модель полезной или приятной привычки."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='habits',
        verbose_name='Пользователь'
    )
    place = models.CharField('Место', max_length=255)
    time = models.TimeField('Время выполнения')
    action = models.CharField('Действие', max_length=255)

    is_pleasant = models.BooleanField(
        'Признак приятной привычки',
        default=False
    )
    related_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Связанная привычка',
        limit_choices_to={'is_pleasant': True}  # Ограничение на уровне БД
    )

    periodicity = models.PositiveSmallIntegerField(
        'Периодичность (в днях)',
        default=1,
        validators=[
            MinValueValidator(1, message='Нельзя выполнять реже, чем 1 раз в 7 дней'),
            MaxValueValidator(7, message='Периодичность не может быть больше 7 дней')
        ]
    )

    reward = models.CharField(
        'Вознаграждение',
        max_length=255,
        null=True, blank=True
    )
    duration = models.PositiveSmallIntegerField(
        'Время на выполнение (в секундах)',
        validators=[MaxValueValidator(120, message='Время выполнения не должно превышать 120 секунд')]
    )

    is_public = models.BooleanField(
        'Признак публичности',
        default=False
    )

    def __str__(self):
        return f'{self.user} будет {self.action} в {self.time} в {self.place}'

    class Meta:
        verbose_name = 'привычка'
        verbose_name_plural = 'привычки'
