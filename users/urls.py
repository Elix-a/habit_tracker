from django.urls import path
from .views import UserRegistrationAPIView

urlpatterns = [
    path('users/register/', UserRegistrationAPIView.as_view(), name='user-register'),
]
