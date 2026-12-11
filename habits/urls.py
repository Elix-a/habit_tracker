from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HabitViewSet, PublicHabitListAPIView, UserRegistrationAPIView

router = DefaultRouter()
router.register(r'habits', HabitViewSet, basename='habit')

urlpatterns = [
    # Регистрация
    path('users/register/', UserRegistrationAPIView.as_view(), name='user-register'),
    # Публичные привычки
    path('habits/public/', PublicHabitListAPIView.as_view(), name='public-habits'),
    # Все CRUD для привычек (через роутер)
    path('', include(router.urls)),
]