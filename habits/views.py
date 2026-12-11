from rest_framework import viewsets, generics, serializers
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import get_user_model
from .models import Habit
from .serializers import HabitSerializer
from .permissions import IsOwner

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        # ДОБАВЛЕНО поле 'username'
        fields = ('username', 'email', 'password', 'first_name', 'last_name')

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Пользователь с таким email уже существует.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserRegistrationAPIView(generics.CreateAPIView):
    """Эндпоинт для регистрации (открыт для всех)."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class HabitViewSet(viewsets.ModelViewSet):
    """
    CRUD для привычек.
    - Пользователь видит и редактирует только СВОИ привычки.
    - При создании автоматически привязывается к текущему пользователю.
    """
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PublicHabitListAPIView(generics.ListAPIView):
    """Список публичных привычек (доступен всем авторизованным)."""
    queryset = Habit.objects.filter(is_public=True)
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]