from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext as _

from cities_light.models import Country, City
from allauth.account.models import EmailAddress

from .services import get_directory_path, normalize_phone_number
from .validators import validate_phone_number
from interaction_with_team.services import is_team_head, is_team_management, is_team_regular_player


class ActiveUsersManager(models.Manager):
    def get_queryset(self):
        '''Менеджер для получения всех не удалённых пользователей'''
        return super().get_queryset().filter(user__is_active=True)


class Profile(models.Model):
    class Sex(models.IntegerChoices):
        FEMALE = 1, _('Женский')
        MALE = 2, _('Мужской')
        COMBAT_HELICOPTER_APACHE = 3, _('Боевой вертолёт апачи')

    user = models.OneToOneField(get_user_model(), verbose_name=_('Пользователь'), editable=False,
                                on_delete=models.CASCADE)
    sex = models.IntegerField(verbose_name=_('Пол'), choices=Sex, null=True, blank=True)
    avatar = models.ImageField(upload_to=get_directory_path, verbose_name=_('Аватар'), blank=True)
    phone_number = models.CharField(max_length=25, verbose_name=_('Номер телефона'),
                                    validators=(validate_phone_number, ), blank=True)
    birth_date = models.DateField(verbose_name=_('Дата рождения'), null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, verbose_name=_('Страна'), null=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, verbose_name=_('Город'), null=True, blank=True)
    slug = models.SlugField(verbose_name='URL', unique=True, db_index=True, null=False, blank=False)
    displayed_fields = {'username': True, 'first_name': True, 'last_name': True, 'email': True, 'sex': True,
                        'avatar': True, 'phone_number': True, 'birth_date': True, 'country': True, 'city': True}
    privacy_fields = {'email', 'phone_number', 'birth_date'}

    objects = models.Manager()  # Получение и удалённых и не удалённых пользователей
    objects_active = ActiveUsersManager()  # Получение не удалённых пользователей

    def save(self, *args, **kwargs):
        self.phone_number = normalize_phone_number(self.phone_number)
        super().save(*args, **kwargs)

    def soft_delete(self):
        for membership in self.user.user_memb.all():
            membership.delete()

        self.user.is_active = False
        self.user.save()

    def restore(self):
        self.user.is_active = True
        self.user.save()

    def get_absolute_url(self):
        return reverse('accounts:profile', kwargs={'profile_slug': self.slug})

    def __str__(self):
        return f'{self.user.username}, pk: {self.pk}'

    class Meta:
        verbose_name = _('Профиль пользователя')
        verbose_name_plural = _('Профили пользователей')
        db_table = 'accounts_profiles'


class ProfilePrivacySettings(models.Model):
    class AccessOptions(models.IntegerChoices):
        NOBODY = 1, _('Никто')
        TEAM_HEAD = 2, _('Глава команды')
        TEAM_MANAGEMENT = 3, _('Правление команды (глава и тренеры)')
        REGULAR_TEAM_PLAYERS = 4, _('Постоянные игроки команды (все, кроме приглашённых)')
        ALL_TEAM_PLAYERS = 5, _('Все игроки команды (в том числе приглашённые игроки)')
        EVERYBODY = 6, _('Все')

    profile = models.OneToOneField(Profile, verbose_name=_('Профиль'), on_delete=models.CASCADE, editable=False,
                                   related_name='privacy_settings')
    email_visibility = models.IntegerField(verbose_name=_('Доступность адреса электронной почты'),
                                           choices=AccessOptions, null=False, blank=False,
                                           default=AccessOptions.NOBODY)
    phone_number_visibility = models.IntegerField(verbose_name=_('Доступность номера телефона'),
                                                  choices=AccessOptions, null=False, blank=False,
                                                  default=AccessOptions.NOBODY)
    birth_date_visibility = models.IntegerField(verbose_name=_('Доступность даты рождения'),
                                                choices=AccessOptions, null=False, blank=False,
                                                default=AccessOptions.NOBODY)

    def get_fields_can_visitor_see(self, visitor: 'get_user_model()') -> set:
        privacy_fields = Profile.privacy_fields
        joint_teams = None
        if not isinstance(visitor, AnonymousUser):
            visitor_teams = set(visitor.team_set.values_list('id', flat=True))
            user_teams = set(self.profile.user.team_set.values_list('id', flat=True))
            joint_teams = visitor_teams & user_teams

        visible_fields = set()
        for field_name in privacy_fields:
            field = getattr(self, f'{field_name}_visibility')
            if field == self.AccessOptions.NOBODY:
                continue
            if field == self.AccessOptions.EVERYBODY:
                visible_fields.add(field_name)
            if joint_teams:
                for team in joint_teams:
                    if field_name in visible_fields:
                        break
                    if field == self.AccessOptions.TEAM_HEAD and is_team_head(visitor, team):
                        visible_fields.add(field_name)
                    elif field == self.AccessOptions.TEAM_MANAGEMENT and is_team_management(visitor, team):
                        visible_fields.add(field_name)
                    elif field == self.AccessOptions.REGULAR_TEAM_PLAYERS and is_team_regular_player(visitor, team):
                        visible_fields.add(field_name)
                    elif field == self.AccessOptions.ALL_TEAM_PLAYERS:
                        visible_fields.add(field_name)
        return visible_fields

    def __str__(self):
        return _(f'Настройки приватности {self.profile.user.username}. pk: {self.pk}')

    class Meta:
        verbose_name = _('Настройки приватности профилей пользователей')
        verbose_name_plural = _('Настройки приватности профилей пользователей')
        db_table = 'accounts_privacy_settings'


class EmailConfirmationLink(models.Model):
    email = models.OneToOneField(EmailAddress, verbose_name=_('email'), editable=False, on_delete=models.CASCADE, related_name='confirmation')
    created = models.DateTimeField(verbose_name=_('Дата отправки'), auto_now=True, null=True, blank=True)
    link_expiry = models.DateTimeField(verbose_name=_('Время действия ссылки'), editable=False, null=True, blank=True)

    class Meta:
        verbose_name = _('Подтверждение адреса электронной почты')
        db_table = 'accounts_email_confirmation'

