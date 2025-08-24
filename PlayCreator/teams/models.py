from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext as _

from .services import get_directory_path
from cities_light.models import Country, City


class Team(models.Model):
    # class TeamType(models.IntegerChoices):
    #     FOOTBALL = 1, _('Футбол')
    #     FLAG = 2, _('Флаг-футбол')

    name = models.CharField(max_length=100, verbose_name=_('Название команды'), unique=True, null=False, blank=False)
    logo = models.ImageField(upload_to=get_directory_path, verbose_name=_('Лого команды'), blank=True)
    # type = models.IntegerField(max_length=50, verbose_name=_('Тип команды'), choices=TeamType, null=False, blank=False)
    info = models.CharField(max_length=5000, verbose_name=_('Информация о команде'), blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, verbose_name=_('Страна'), null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, verbose_name=_('Город'), null=True, blank=True)
    created_at = models.DateField(verbose_name=_('Дата регистрации'), auto_now_add=True, null=True, blank=True)
    slug = models.SlugField(max_length=100, verbose_name='URL', unique=True, db_index=True)
    users = models.ManyToManyField(get_user_model(), through='UserTeamMembership')

    def get_absolute_url(self):
        return reverse('team_profile', kwargs={'team_slug': self.slug})

    def __str__(self):
        return f'{self.__class__.__name__}: {self.name}, pk: {self.pk}'

    class Meta:
        verbose_name = _('Профиль команды')
        verbose_name_plural = _('Профили команд')
        db_table = 'teams'


class UserTeamMembership(models.Model):
    class Status(models.IntegerChoices):
        HEAD = 1, _('Глава команды')
        COACH = 2, _('Тренер')
        PLAYER = 3, _('Постоянный игрок')
        GUEST = 4, _('Приглашённый игрок')

    PLAYER_NUMBERS = [(None, '-')]
    PLAYER_NUMBERS.extend([(i, i) for i in range(100)])

    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name=_('Пользователь'), related_name='user_memb')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, verbose_name=_('Команда'), related_name='team_memb')
    status = models.IntegerField(verbose_name=_('Статус игрока'), choices=Status, null=False, blank=False)
    positions = models.CharField(max_length=255, verbose_name=_('Позиция'), null=True, blank=True)
    number = models.IntegerField(verbose_name=_('Номер игрока'), choices=PLAYER_NUMBERS, null=True, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: {self.pk}'

    class Meta:
        verbose_name = _('Информация об игроке')
        verbose_name_plural = _('Информация об игроке')
        db_table = 'team_user_membership'
