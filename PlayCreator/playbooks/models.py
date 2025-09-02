from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext as _

from teams.models import Team
from .enums import PlaybookType, AccessOptions, TeamType, PlayerPositionType, FillType, SymbolType, ActionLineType, \
    FinalActionType, FigureType
from .constants import PLAYBOOK_NAME_MAX_LENGTH, SCHEME_NAME_MAX_LENGTH
from .services import get_directory_path


class Playbook(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    name = models.CharField(verbose_name=_('Название'), max_length=PLAYBOOK_NAME_MAX_LENGTH)
    playbook_type = models.IntegerField(verbose_name=_('Тип плейбука'), choices=PlaybookType)
    info = models.TextField(verbose_name=_('Информация о плейбуке'), blank=True, null=True)
    created_at = models.DateTimeField(verbose_name=_('Дата регистрации'), auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name=_('Дата регистрации'), auto_now=True)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, verbose_name=_('Команда'), related_name='playbooks')

    def __str__(self):
        return f'{self.__class__.__name__}: {self.name}, pk: {self.pk}'

    class Meta:
        verbose_name = _('0. Плейбук')
        verbose_name_plural = _('0. Плейбуки')
        db_table = 'playbooks'


class PlaybookAccessSettings(models.Model):
    who_can_edit = models.IntegerField(verbose_name=_('Кто может редактировать'), choices=AccessOptions,
                                       default=AccessOptions.TEAM_MANAGEMENT)
    who_can_see = models.IntegerField(verbose_name=_('Кто может просматривать'), choices=AccessOptions,
                                      default=AccessOptions.REGULAR_TEAM_PLAYERS)
    playbook = models.OneToOneField(Playbook, on_delete=models.CASCADE, verbose_name=_('Плейбук'), related_name='settings')

    class Meta:
        verbose_name = _('0. Плейбук (настройки)')
        verbose_name_plural = _('0. Плейбуки (настройки)')
        db_table = 'playbook_settings'


class Scheme(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    name = models.CharField(verbose_name=_('Название'), max_length=SCHEME_NAME_MAX_LENGTH)
    row_index = models.PositiveIntegerField(verbose_name=_('Порядковый номер'))
    zoom = models.PositiveIntegerField(verbose_name=_('Приближение'))
    view_point_x = models.FloatField(verbose_name=_('Точка камеры по X'))
    view_point_y = models.FloatField(verbose_name=_('Точка камеры по Y'))
    first_team = models.IntegerField(verbose_name=_('Тип первой команды'), choices=TeamType, null=True, blank=True)
    second_team = models.IntegerField(verbose_name=_('Тип второй команды'), choices=TeamType, null=True, blank=True)
    first_team_position = models.PositiveIntegerField(verbose_name=_('Позиция первой команды'), null=True, blank=True)
    note = models.TextField(verbose_name=_('Замечания к схеме'), blank=True, null=True)
    # image = models.ImageField(upload_to=get_directory_path, verbose_name=_('Изображение схемы'), blank=True)
    playbook = models.ForeignKey(Playbook, on_delete=models.CASCADE, verbose_name=_('Плейбук'), related_name='schemes')

    def __str__(self):
        return f'{self.__class__.__name__}: {self.name}, pk: {self.pk}'

    class Meta:
        verbose_name = _('1. Схема')
        verbose_name_plural = _('1. Схемы')
        db_table = 'playbook_schemes'


class Player(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    team_type = models.IntegerField(verbose_name=_('Тип игрока'), choices=TeamType)
    position = models.IntegerField(verbose_name=_('Позиция игрока'), choices=PlayerPositionType)
    text = models.CharField(verbose_name=_('Текст игрока'), max_length=2, blank=False, null=False)
    text_color = models.CharField(verbose_name=_('Цвет текста'), max_length=7)
    player_color = models.CharField(verbose_name=_('Цвет игрока'), max_length=7)
    fill_type = models.IntegerField(verbose_name=_('Тип заливки'), choices=FillType, blank=True, null=True)
    symbol_type = models.IntegerField(verbose_name=_('Тип символа'), choices=SymbolType, blank=True, null=True)
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='players')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('2. Игрок')
        verbose_name_plural = _('2. Игроки')
        db_table = 'playbook_players'


class Action(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name=_('Игрок'), related_name='actions')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('3. Действие')
        verbose_name_plural = _('3. Действия')
        db_table = 'playbook_actions'


class ActionLine(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    x1 = models.FloatField(verbose_name=_('Координата X1'))
    y1 = models.FloatField(verbose_name=_('Координата Y1'))
    x2 = models.FloatField(verbose_name=_('Координата X2'))
    y2 = models.FloatField(verbose_name=_('Координата Y2'))
    line_type = models.IntegerField(verbose_name=_('Тип действия'), choices=ActionLineType)
    thickness = models.PositiveIntegerField(verbose_name=_('Толщина линии'))
    color = models.CharField(verbose_name=_('Цвет линии'), max_length=7)
    action = models.ForeignKey(Action, on_delete=models.CASCADE, verbose_name=_('Действие'), related_name='action_lines')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('4. Линия действия')
        verbose_name_plural = _('4. Линии действия')
        db_table = 'playbook_action_lines'


class FinalAction(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    action_type = models.IntegerField(verbose_name=_('Тип действия'), choices=FinalActionType)
    angle = models.FloatField(verbose_name=_('Угол поворота'))
    line_thickness = models.PositiveIntegerField(verbose_name=_('Толщина линий'))
    color = models.CharField(verbose_name=_('Цвет линий'), max_length=7)
    action = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name=_('Действие'), related_name='final_actions')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('5. Финальное действие')
        verbose_name_plural = _('5. Финальные действия')
        db_table = 'playbook_final_actions'


class Figure(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    width = models.FloatField(verbose_name=_('Ширина'))
    height = models.FloatField(verbose_name=_('Высота'))
    figure_type = models.IntegerField(verbose_name=_('Тип фигуры'), choices=FigureType)
    border = models.BooleanField(verbose_name=_('Наличие границы'))
    border_thickness = models.PositiveIntegerField(verbose_name=_('Толщина границы'))
    border_color = models.CharField(verbose_name=_('Цвет границы'), max_length=7)
    fill = models.BooleanField(verbose_name=_('Наличие заливки'))
    fill_opacity = models.CharField(verbose_name=_('Прозрачность заливки'), max_length=3)
    fill_color = models.CharField(verbose_name=_('Цвет заливки'), max_length=7)
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='figures')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('6. Фигура')
        verbose_name_plural = _('6. Фигуры')
        db_table = 'playbook_figures'


class Label(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    text = models.CharField(verbose_name=_('Текст'))
    font_type = models.CharField(verbose_name=_('Шрифт'))
    font_size = models.PositiveIntegerField(verbose_name=_('Размер шрифта'))
    font_bold = models.BooleanField(verbose_name=_('Жирный?'))
    font_italic = models.BooleanField(verbose_name=_('Курсив?'))
    font_underline = models.BooleanField(verbose_name=_('Подчёркнутый?'))
    font_color = models.CharField(verbose_name=_('Цвет шрифта'), max_length=7)
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    width = models.FloatField(verbose_name=_('Ширина'))
    height = models.FloatField(verbose_name=_('Высота'))
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='labels')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('7. Надпись')
        verbose_name_plural = _('7. Надписи')
        db_table = 'playbook_labels'


class PencilLine(models.Model):
    uuid = models.UUIDField(verbose_name=_('UUID'), editable=False)
    x1 = models.FloatField(verbose_name=_('Координата X1'))
    y1 = models.FloatField(verbose_name=_('Координата Y1'))
    x2 = models.FloatField(verbose_name=_('Координата X2'))
    y2 = models.FloatField(verbose_name=_('Координата Y2'))
    thickness = models.PositiveIntegerField(verbose_name=_('Толщина линии'))
    color = models.CharField(verbose_name=_('Цвет линии'), max_length=7)
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='pencil_lines')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('8. Линии карандаша')
        verbose_name_plural = _('8. Линии карандаша')
        db_table = 'playbook_pencil_lines'

