import re

from rest_framework import serializers
from django.utils.translation import gettext as _
from django.core.validators import MinValueValidator, MaxValueValidator

from playbooks.models import Playbook

font_size_validator = (MinValueValidator(8), MaxValueValidator(36))


def get_field_width(playbook_type: 'Playbook.PlaybookType') -> int:
    if playbook_type == Playbook.PlaybookType.FOOTBALL:
        field_width = 534
    elif playbook_type == Playbook.PlaybookType.FLAG:
        field_width = 508
    return field_width


def get_field_length(playbook_type: 'Playbook.PlaybookType') -> int:
    if playbook_type == Playbook.PlaybookType.FOOTBALL:
        field_length = 1200
    elif playbook_type == Playbook.PlaybookType.FLAG:
        field_length = 1400
    return field_length


def validate_playbook_type(value: int) -> int:
    if value not in (0, 1):
        raise serializers.ValidationError(_('Неверный тип плейбука.'))
    return int(value)



def validate_x(value: float | int, playbook_type: 'Playbook.PlaybookType') -> float | int:
    field_width = get_field_width(playbook_type)
    if not 0 <= value <= field_width:
        raise serializers.ValidationError(
            _('Координата по оси X должна быть в диапазоне от 0 до {field_width}.'.format(field_width=field_width))
        )
    return value


def validate_y(value: float | int, playbook_type: 'Playbook.PlaybookType') -> float | int:
    field_length = get_field_length(playbook_type)
    if not 0 <= value <= field_length:
        raise serializers.ValidationError(
            _('Координата по оси Y должна быть в диапазоне от 0 до {field_length}.'.format(field_length=field_length))
        )
    return value


def validate_width(value: float | int, x: float | int, playbook_type: 'Playbook.PlaybookType') -> float | int:
    field_width = get_field_width(playbook_type)
    if value + x > field_width:
        raise serializers.ValidationError(
            _('Координата по оси X + ширина не должна превышать {field_width}.'.format(field_width=field_width))
        )
    return value


def validate_height(value: float | int, y: float | int, playbook_type: 'Playbook.PlaybookType') -> float | int:
    field_length = get_field_length(playbook_type)
    if value + y > field_length:
        raise serializers.ValidationError(
            _('Координата по оси Y + высота не должна превышать {field_length}.'.format(field_length=field_length))
        )
    return value


def validate_first_team_position(value: int, playbook_type: 'Playbook.PlaybookType') -> int:
    if playbook_type == Playbook.PlaybookType.FOOTBALL:
        max_value = 100
    elif playbook_type == Playbook.PlaybookType.FLAG:
        max_value = 50
    if not 0 <= value <= max_value:
        raise serializers.ValidationError(
            _('Позиция первой команды на поле должна быть в диапазоне от 0 до {max_value}.'.format(max_value=max_value))
        )
    return value


def validate_figure_border_and_fill(border: bool, fill: bool) -> None:
    if border is False and fill is False:
        raise serializers.ValidationError(_('У фигуры не могут одновременно отсутствовать границы и заливка.'))


def validate_hex_color(color: str) -> str:
    if not re.fullmatch(r'^#[a-f\d]{6}$', color):
        raise serializers.ValidationError(_('Некорректный формат HEX-цвета. Пример "#FF00FF".'))
    return color


def validate_opacity_hex_value(opacity: str) -> str:
    if not re.fullmatch(r'^#[a-f\d]{2}$', opacity):
        raise serializers.ValidationError(_('Некорректный формат HEX-прозрачности. Пример "#5A".'))
    return opacity
