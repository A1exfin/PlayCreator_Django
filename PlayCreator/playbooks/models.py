from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext as _

from teams.models import Team
from .services import get_directory_path


class TeamType(models.IntegerChoices):###########?????????????????????????????????????????
    OFFENCE = 0, _('Нападение')
    KICKOFF = 1, _('Кик-офф')
    PUNT_KICK = 2, _('Пробитие панта')
    FIELD_GOAL_OFF = 3, _('Пробитие филд-гола')
    DEFENCE = 4, _('Защита')
    KICK_RET = 5, _('Возврат кик-офа')
    PUNT_RET = 6, _('Возврат панта')
    FIELD_GOAl_DEF = 7, _('Защита против филд-гола')
    OFFENCE_ADD = 8, _('Дополнительный игрок в нападении')


class ActionType(models.IntegerChoices):#????????????????????????????????
    # MOVE = 0, _('Движение')
    # ERASE = 1, _('Стирание')
    ROUTE = 2, _('Маршрут')
    BLOCK = 3, _('Блок')
    MOTION = 4, _('Движение до снепа')
    # RECTANGLE = 5, _('Прямоугольник')
    # ELLIPSE = 6, _('Эллипс')
    # PENCIL = 7, _('Карандаш')
    # LABEL = 8, _('Надпись')


class Playbook(models.Model):
    class PlaybookType(models.IntegerChoices):####????????????????????????????????????????????
        FOOTBALL = 0, _('Футбол')
        FLAG = 1, _('Флаг-футбол')

    name = models.CharField(verbose_name=_('Название'), max_length=50)
    info = models.TextField(verbose_name=_('Информация о плейбуке'), blank=True, null=True)
    type = models.IntegerField(verbose_name=_('Тип плейбука'), choices=PlaybookType)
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
    class AccessOptions(models.IntegerChoices):
        TEAM_HEAD = 0, _('Глава команды')
        TEAM_MANAGEMENT = 1, _('Правление команды (глава и тренеры)')
        REGULAR_TEAM_PLAYERS = 2, _('Постоянные игроки команды (все, кроме приглашённых)')
        ALL_TEAM_PLAYERS = 3, _('Все игроки команды (в том числе приглашённые игроки)')
        EVERYBODY = 4, _('Все')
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
    name = models.CharField(verbose_name=_('Название'), max_length=50)
    comment = models.TextField(verbose_name=_('Замечания к схеме'), blank=True, null=True)
    row_number = models.PositiveIntegerField(verbose_name=_('Номер строки'))
    view_point_x = models.FloatField(verbose_name=_('Точка камеры по X'))
    view_point_y = models.FloatField(verbose_name=_('Точка камеры по Y'))
    first_team = models.IntegerField(verbose_name=_('Тип первой команды'), choices=TeamType,
                                     null=True, blank=True)##############################################################
    second_team = models.IntegerField(verbose_name=_('Тип второй команды'), choices=TeamType,
                                      null=True, blank=True)    ###########################################################
    first_team_position = models.PositiveIntegerField(verbose_name=_('Позиция первой команды'), null=True, blank=True)
    # image = models.ImageField(upload_to=get_directory_path, verbose_name=_('Изображение схемы'), blank=True)
    playbook = models.ForeignKey(Playbook, on_delete=models.CASCADE, verbose_name=_('Плейбук'), related_name='schemes')

    def __str__(self):
        return f'{self.__class__.__name__}: {self.name}, pk: {self.pk}'

    class Meta:
        verbose_name = _('1. Схема')
        verbose_name_plural = _('1. Схемы')
        db_table = 'playbook_schemes'


class Player(models.Model):
    class FillType(models.IntegerChoices):#????????????????????????????????????????????????????
        WHITE = 0, _('Без заливки')
        FULL = 1, _('Полная')
        LEFT = 2, _('Слева')
        RIGHT = 3, _('Справа')
        MID = 4, _('По центру')

    class SymbolType(models.IntegerChoices):#???????????????????????????????????????????????
        LETTER = 0, _('Буква')
        CROSS = 1, _('Крест')
        TRIANGLE_BOT = 2, _('Треугольник (вершина внизу)')
        TRIANGLE_TOP = 3, _('Треугольник (вершина вверху)')

    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    team_type = models.IntegerField(verbose_name=_('Тип игрока'), choices=TeamType)
    player_position = models.CharField(verbose_name=_('Позиция игрока'), max_length=2)  #&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&& ВАЛИДАТОР????????????????
    current_action_number = models.PositiveIntegerField(verbose_name=_('Текущий номер действия'))
    text = models.CharField(verbose_name=_('Текст на игроке'), max_length=2, blank=False, null=False)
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


class Line(models.Model):
    x1 = models.FloatField(verbose_name=_('Координата X1'))
    y1 = models.FloatField(verbose_name=_('Координата Y1'))
    x2 = models.FloatField(verbose_name=_('Координата X2'))
    y2 = models.FloatField(verbose_name=_('Координата Y2'))
    action_number = models.PositiveIntegerField(verbose_name=_('Номер действия'))
    thickness = models.PositiveIntegerField(verbose_name=_('Толщина линии'))
    color = models.CharField(verbose_name=_('Цвет линии'), max_length=7)
    action_type = models.IntegerField(verbose_name=_('Тип действия'), choices=ActionType)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name=_('Игрок'), related_name='lines')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('3. Линия')
        verbose_name_plural = _('3. Линии')
        db_table = 'playbook_lines'


class FinalActionArrow(models.Model):
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    angle = models.FloatField(verbose_name=_('Угол поворота'))
    line_thickness = models.PositiveIntegerField(verbose_name=_('Толщина линий'))
    color = models.CharField(verbose_name=_('Цвет линий'), max_length=7)
    action_number = models.PositiveIntegerField(verbose_name=_('Номер действия'))
    action_type = models.IntegerField(verbose_name=_('Тип действия'), choices=ActionType, default=ActionType.ROUTE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name=_('Игрок'),
                               related_name='final_action_arrows')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('4. Финальный символ(стрелка)')
        verbose_name_plural = _('4. Финальные символы(стрелки)')
        db_table = 'playbook_final_action_arrow'


class FinalActionLine(models.Model):
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    angle = models.FloatField(verbose_name=_('Угол поворота'))
    line_thickness = models.PositiveIntegerField(verbose_name=_('Толщина линии'))
    color = models.CharField(verbose_name=_('Цвет линии'), max_length=7)
    action_number = models.PositiveIntegerField(verbose_name=_('Номер действия'))
    action_type = models.IntegerField(verbose_name=_('Тип действия'), choices=ActionType, default=ActionType.BLOCK)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, verbose_name=_('Игрок'),
                               related_name='final_action_lines')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('5. Финальный символ(линия)')
        verbose_name_plural = _('5. Финальные символы(линия)')
        db_table = 'playbook_final_action_line'


class Ellipse(models.Model):
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    width = models.FloatField(verbose_name=_('Ширина'))
    height = models.FloatField(verbose_name=_('Высота'))
    border = models.BooleanField(verbose_name=_('Наличие границы'))
    border_thickness = models.PositiveIntegerField(verbose_name=_('Толщина границы'))
    border_color = models.CharField(verbose_name=_('Цвет границы'), max_length=7)
    fill = models.BooleanField(verbose_name=_('Наличие заливки'))
    fill_opacity = models.CharField(verbose_name=_('Прозрачность заливки'), max_length=3)
    fill_color = models.CharField(verbose_name=_('Цвет заливки'), max_length=7)
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='ellipses')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('6. Эллипс')
        verbose_name_plural = _('6. Эллипсы')
        db_table = 'playbook_ellipses'


class Rectangle(models.Model):
    x = models.FloatField(verbose_name=_('Координата по X'))
    y = models.FloatField(verbose_name=_('Координата по Y'))
    width = models.FloatField(verbose_name=_('Ширина'))
    height = models.FloatField(verbose_name=_('Высота'))
    border = models.BooleanField(verbose_name=_('Наличие границы'))
    border_thickness = models.PositiveIntegerField(verbose_name=_('Толщина границы'))
    border_color = models.CharField(verbose_name=_('Цвет границы'), max_length=7)
    fill = models.BooleanField(verbose_name=_('Наличие заливки'))
    fill_opacity = models.CharField(verbose_name=_('Прозрачность заливки'), max_length=3)
    fill_color = models.CharField(verbose_name=_('Цвет заливки'), max_length=7)
    scheme = models.ForeignKey(Scheme, on_delete=models.CASCADE, verbose_name=_('Схема'), related_name='rectangles')

    def __str__(self):
        return f'{self.__class__.__name__}: pk: {self.pk}'

    class Meta:
        verbose_name = _('7. Прямоугольник')
        verbose_name_plural = _('7. Прямоугольники')
        db_table = 'playbook_rectangles'


class Label(models.Model):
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
        verbose_name = _('8. Надпись')
        verbose_name_plural = _('8. Надписи')
        db_table = 'playbook_labels'


class PencilLine(models.Model):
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
        verbose_name = _('9. Линии карандаша')
        verbose_name_plural = _('9. Линии карандаша')
        db_table = 'playbook_pencil_lines'

