from django.db import models
from django.utils.translation import gettext as _


class PlaybookType(models.IntegerChoices):
    FOOTBALL = 0, _('Футбол')
    FLAG = 1, _('Флаг-футбол')


class AccessOptions(models.IntegerChoices):
    TEAM_HEAD = 0, _('Глава команды')
    TEAM_MANAGEMENT = 1, _('Правление команды (глава и тренеры)')
    REGULAR_TEAM_PLAYERS = 2, _('Постоянные игроки команды (все, кроме приглашённых)')
    ALL_TEAM_PLAYERS = 3, _('Все игроки команды (в том числе приглашённые игроки)')
    EVERYBODY = 4, _('Все')


class TeamType(models.IntegerChoices):
    OFFENCE = 0, _('Нападение')
    KICKOFF = 1, _('Кик-офф')
    PUNT = 2, _('Пробитие панта')
    FIELD_GOAL_OFF = 3, _('Пробитие филд-гола')
    DEFENCE = 4, _('Защита')
    KICK_RET = 5, _('Возврат кик-офа')
    PUNT_RET = 6, _('Возврат панта')
    FIELD_GOAl_DEF = 7, _('Защита против филд-гола')
    OFFENCE_ADD = 8, _('Дополнительный игрок в нападении')


class PlayerPositionType(models.IntegerChoices):
    CENTER = 0, _('Центр')
    OTHER = 1, _('Другой')


class FillType(models.IntegerChoices):
    WHITE = 0, _('Без заливки')
    FULL = 1, _('Полная')
    LEFT = 2, _('Слева')
    RIGHT = 3, _('Справа')
    MID = 4, _('По центру')


class SymbolType(models.IntegerChoices):
    LETTER = 0, _('Буква')
    CROSS = 1, _('Крест')
    TRIANGLE_BOT = 2, _('Треугольник (вершина внизу)')
    TRIANGLE_TOP = 3, _('Треугольник (вершина вверху)')


class ActionLineType(models.IntegerChoices):
    ROUTE = 0, _('Маршрут')
    BLOCK = 1, _('Блок')
    MOTION = 2, _('Движение до снепа')


class FinalActionType(models.IntegerChoices):
    ARROW = 0, _('Стрелка')
    LINE = 1, _('Линия')


class FigureType(models.IntegerChoices):
    RECTANGLE = 0, _('Прямоугольник')
    ELLIPSE = 1, _('Эллипс')


