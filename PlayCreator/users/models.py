from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', verbose_name='Аватар', blank=True)
    phone_number = models.CharField(max_length=15, verbose_name='Номер телефона', blank=True)
    birth_date = models.DateField(verbose_name='Дата рождения', null=True, blank=True)
    positions = models.CharField(max_length=255, verbose_name='Позиция игрока', null=True, blank=True)
    number = models.IntegerField(verbose_name='Номер игрока', null=True, blank=True)
    country = models.CharField(max_length=50, verbose_name='Страна', blank=True)
    city = models.CharField(max_length=50, verbose_name='Город', blank=True)
    slug = models.SlugField(verbose_name='slug', unique=True, db_index=True, null=False, blank=False)
    slug_field_name = 'user.username'

    def get_absolute_url(self):
        return reverse('home')

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'
        db_table = 'users_profiles'

    def __str__(self):
        return self.user.username

