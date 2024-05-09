from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import UserLoginView, UserRegistrationView, home_page


app_name = 'users'

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('registration/', UserRegistrationView.as_view(), name='registration'),
]