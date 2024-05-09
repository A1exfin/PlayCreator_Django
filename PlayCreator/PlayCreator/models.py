from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class Team(models.Model):
    TEAM_TYPE = [
        ('football', 'Футбол'),
        ('flag', 'Флаг-футбол')
    ]

    team_name = models.CharField(max_length=100, verbose_name='Название команды', null=False, blank=False)
    team_logo = models.ImageField(upload_to='team_logos/', verbose_name='Лого команды', blank=True)
    team_type = models.CharField(max_length=50, verbose_name='Тип команды', choices=TEAM_TYPE, null=False, blank=False)
    team_info = models.CharField(max_length=100, verbose_name='История команды', blank=True)
    country = models.CharField(max_length=50, verbose_name='Страна команды', blank=True)
    city = models.CharField(max_length=50, verbose_name='Город команды', blank=True)
    created_at = models.DateField(verbose_name='Дата регистрации', auto_now_add=True, null=True, blank=True)
    slug = models.SlugField(unique=True, db_index=True, null=False, blank=False)
    slug_field_name = 'team_name'

    class Meta:
        verbose_name = 'Профиль команды'
        verbose_name_plural = 'Профили команд'
        db_table = 'playcreator_teams'

    def __str__(self):
        return self.team_name


class UserTeamStatus(models.Model):
    STATUS = [
        ('head', 'Глава команды'),
        ('coach', 'Тренер'),
        ('player', 'Игрок'),
        ('guest', 'Приглашённый игрок'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, verbose_name='Статус игрока', choices=STATUS, null=False, blank=False)

    class Meta:
        db_table = 'playcreator_users_teams'