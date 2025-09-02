from typing import TYPE_CHECKING, Any

from rest_framework import serializers
from django.utils.translation import gettext as _

from teams.models import Team
from playbooks.models import (Playbook, PlaybookAccessSettings, Scheme, Player, Action, ActionLine, FinalAction,
                              Figure, Label, PencilLine)
from playbooks.constants import (PLAYER_SIZE, LINE_THICKNESS, PLAYBOOK_NAME_MAX_LENGTH, SCHEME_NAME_MAX_LENGTH, ZOOM,
                                 FONT_SIZE)
from playbooks.enums import (PlaybookType, TeamType, PlayerPositionType, FillType, SymbolType, FinalActionType,
                             ActionLineType, FigureType, AccessOptions)
from .validation_mixins import ValidatePointCoordinatesMixin, ValidateLineCoordinatesMixin, ValidateUUIDMixin
from .validators import (validate_x, validate_y, validate_first_team_position, validate_hex_color,
                         validate_opacity_hex_value, validate_width, validate_height, validate_figure_border_and_fill)


class FigureSerializer(serializers.ModelSerializer, ValidatePointCoordinatesMixin, ValidateUUIDMixin):
    border_thickness = serializers.IntegerField(
        min_value=LINE_THICKNESS.min, max_value=LINE_THICKNESS.max,
        error_messages={'min_value': _('Минимальная толщина линии {thickness_min}.'
                                       .format(thickness_min=LINE_THICKNESS.min)),
                        'max_value': _('Максимальная толщина линии {thickness_max}.'
                                       .format(thickness_max=LINE_THICKNESS.max))}
    )

    class Meta:
        model = Figure
        fields = ('pk', 'uuid', 'figure_type', 'x', 'y', 'width', 'height',
                  'border', 'border_thickness', 'border_color',
                  'fill', 'fill_opacity', 'fill_color', )

    def validate_figure_type(self, value: int) -> int:
        if value not in FigureType.values:
            raise serializers.ValidationError(
                _('Неверный тип фигуры.')
            )
        return value

    def validate_border_color(self, value: str) -> str:
        return validate_hex_color(value)

    def validate_fill_opacity(self, value: str) -> str:
        return validate_opacity_hex_value(value)

    def validate_fill_color(self, value: str) -> str:
        return validate_hex_color(value)

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        playbook_type = self.context.get('playbook_type')
        x = data.get('x')
        y = data.get('y')
        width = data.get('width')
        height = data.get('height')
        validate_width(width, x, playbook_type)
        validate_height(height, y, playbook_type)
        border = data.get('border')
        fill = data.get('fill')
        validate_figure_border_and_fill(border, fill)
        return data


class LabelSerializer(serializers.ModelSerializer, ValidatePointCoordinatesMixin, ValidateUUIDMixin):
    font_size = serializers.IntegerField(
        min_value=FONT_SIZE.min, max_value=FONT_SIZE.max,
        error_messages={'min_value': _('Минимальный размер шрифта {font_min}.'.format(font_min=FONT_SIZE.min)),
                        'max_value': _('Максимальный размер шрифта {font_max}.'.format(font_max=FONT_SIZE.max))}
    )

    class Meta:
        model = Label
        fields = ('pk', 'uuid', 'text', 'font_type', 'font_size', 'font_bold', 'font_italic', 'font_underline',
                  'font_color', 'x', 'y', 'width', 'height', )

    def validate_font_type(self, value: str) -> str: ###########################
        return value

    def validate_font_color(self, value: str) -> str:
        return validate_hex_color(value)

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        playbook_type = self.context.get('playbook_type')
        x = data.get('x')
        y = data.get('y')
        width = data.get('width')
        height = data.get('height')
        validate_width(width, x, playbook_type)
        validate_height(height, y, playbook_type)
        return data


class PencilLineSerializer(serializers.ModelSerializer, ValidateLineCoordinatesMixin, ValidateUUIDMixin):
    thickness = serializers.IntegerField(
        min_value=LINE_THICKNESS.min, max_value=LINE_THICKNESS.max,
        error_messages={'min_value': _('Минимальная толщина линии {min_thickness}.'
                                       .format(min_thickness=LINE_THICKNESS.min)),
                        'max_value': _('Максимальная толщина линии {max_thickness}.'
                                       .format(max_thickness=LINE_THICKNESS.max))}
    )

    class Meta:
        model = PencilLine
        fields = ('pk', 'uuid', 'x1', 'y1', 'x2', 'y2', 'thickness', 'color', )

    def validate_color(self, value: str) -> str:
        return validate_hex_color(value)


class ActionLineSerializer(serializers.ModelSerializer, ValidateLineCoordinatesMixin, ValidateUUIDMixin):
    thickness = serializers.IntegerField(
        min_value=LINE_THICKNESS.min, max_value=LINE_THICKNESS.max,
        error_messages={'min_value': _('Минимальная толщина линии {min_thickness}.'
                                       .format(min_thickness=LINE_THICKNESS.min)),
                        'max_value': _('Максимальная толщина линии {max_thickness}.'
                                       .format(max_thickness=LINE_THICKNESS.max))}
    )

    class Meta:
        model = ActionLine
        fields = ('pk', 'uuid', 'x1', 'y1', 'x2', 'y2', 'line_type', 'thickness', 'color')

    def validate_line_type(self, value: int) -> int:
        if value not in ActionLineType.values:
            raise serializers.ValidationError(_('Неверный тип линии действия.'))
        return value

    def validate_color(self, value: str) -> str:
        return validate_hex_color(value)


class FinalActionSerializer(serializers.ModelSerializer, ValidatePointCoordinatesMixin, ValidateUUIDMixin):
    angle = serializers.FloatField(min_value=0, max_value=360,
                                   error_messages={
                                       'min_value': _('Минимальное значение угла поворота 0 градусов.'),
                                       'max_value': _('Максимальное значение угла поворота 360 градусов.'),
                                     })
    line_thickness = serializers.IntegerField(min_value=LINE_THICKNESS.min, max_value=LINE_THICKNESS.max,
                                              error_messages={
                                                  'min_value': _('Минимальная толщина линии {min_thickness}.'
                                                                 .format(min_thickness=LINE_THICKNESS.min)),
                                                  'max_value': _('Максимальная толщина линии {max_thickness}.'
                                                                 .format(max_thickness=LINE_THICKNESS.max))}
                                              )

    class Meta:
        model = FinalAction
        fields = ('pk', 'uuid', 'x', 'y', 'action_type', 'angle', 'line_thickness', 'color')

    def validate_action_type(self, value: int) -> int:
        if value not in FinalActionType.values:
            raise serializers.ValidationError(_('Неверный тип финального действия.'))
        return value

    def validate_color(self, value: str) -> str:
        return validate_hex_color(value)


class ActionSerializer(serializers.ModelSerializer, ValidateUUIDMixin):
    action_lines = ActionLineSerializer(many=True, required=True)
    final_actions = FinalActionSerializer(many=True, required=True)

    class Meta:
        model = Action
        fields = ('pk', 'uuid',
                  'action_lines', 'final_actions')


class PlayerSerializer(serializers.ModelSerializer, ValidatePointCoordinatesMixin, ValidateUUIDMixin):
    text = serializers.CharField(
        max_length=2, error_messages={'max_length': 'Длина текста игрока не должна превышать 2 символа.'}
    )

    actions = ActionSerializer(many=True, required=False)

    class Meta:
        model = Player
        fields = ('pk', 'uuid', 'x', 'y', 'team_type', 'position', 'text', 'text_color', 'player_color',
                  'fill_type', 'symbol_type',
                  'actions')

    def validate_team_type(self, value: int) -> int:
        if value not in TeamType.values:
            raise serializers.ValidationError(
                _('Неверный тип команды.')
            )
        return value

    def validate_position(self, value: int) -> int:
        if value not in PlayerPositionType.values:
            raise serializers.ValidationError(
                _('Неверный тип позиции игрока.')
            )
        return value

    def validate_text_color(self, value: str) -> str:
        return validate_hex_color(value)

    def validate_player_color(self, value: str) -> str:
        return validate_hex_color(value)

    def validate_fill_type(self, value: int) -> int:
        if value not in FillType.values:
            raise serializers.ValidationError(_('Неверный тип заливки.'))
        return value

    def validate_symbol_type(self, value: int) -> int:
        if value not in SymbolType.values:
            raise serializers.ValidationError(_('Неверный тип символа.'))
        return value

    def validate(self, data):
        playbook_type = self.context.get('playbook_type')
        x = data.get('x')
        y = data.get('y')
        team_type = data.get('type')
        fill_type = data.get('fill_type')
        symbol_type = data.get('symbol_type')
        text = data.get('text')
        if team_type in (TeamType.OFFENCE, TeamType.OFFENCE_ADD, TeamType.KICKOFF,
                         TeamType.PUNT, TeamType.FIELD_GOAL_OFF) and symbol_type is not None:
            raise serializers.ValidationError(
                _('Для игроков команд нападения, пробития кикофа, пробития панта, и пробития филд-гола символ должен быть None.')
            )
        if team_type in (TeamType.DEFENCE, TeamType.KICK_RET, TeamType.PUNT_RET, TeamType.FIELD_GOAl_DEF):
            if fill_type is not None:
                raise serializers.ValidationError(
                    _('Для игроков команд защиты, возврата кикофа, возврата панта и защиты от филд-гола заливка должна быть None.')
                )
            if len(text) > 1:
                raise serializers.ValidationError(
                    _('Длина текста игрока второй команды не должна превышать 1 символ.')
                )
        validate_width(PLAYER_SIZE, x, playbook_type)
        validate_height(PLAYER_SIZE, y, playbook_type)
        return data


class SchemeSerializer(serializers.ModelSerializer, ValidateUUIDMixin):
    name = serializers.CharField(
        max_length=SCHEME_NAME_MAX_LENGTH,
        error_messages={'max_length': _('Длина названия схемы не должна превышать {max_length} символов.'
                                        .format(max_length=SCHEME_NAME_MAX_LENGTH))}
    )
    row_index = serializers.IntegerField(
        min_value=0,
        error_messages={'min_value': _('Строка схемы не может быть меньше 0.')}
    )
    zoom = serializers.IntegerField(
        min_value=ZOOM.min, max_value=ZOOM.max,
        error_messages={'min_value': _('Значение приближения не может быть меньше {zoom_min}.'
                                       .format(zoom_min=ZOOM.min)),
                        'max_value': _('Значение приближения не может быть больше {zoom_max}.'
                                       .format(zoom_max=ZOOM.max))}
    )

    players = PlayerSerializer(many=True, required=False)
    figures = FigureSerializer(many=True, required=False)
    labels = LabelSerializer(many=True, required=False)
    pencil_lines = PencilLineSerializer(many=True, required=False)

    class Meta:
        model = Scheme
        fields = ('pk', 'uuid', 'name', 'row_index', 'zoom', 'view_point_x', 'view_point_y',
                  'first_team', 'second_team', 'first_team_position', 'note',
                  'figures', 'labels', 'pencil_lines', 'players', )

    def validate_view_point_x(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type')
        validate_x(value, playbook_type)
        return value

    def validate_view_point_y(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type')
        validate_y(value, playbook_type)
        return value

    def validate_first_team_position(self, value: int) -> int:
        playbook_type = self.context.get('playbook_type')
        validate_first_team_position(value, playbook_type)
        return value

    def validate_first_team(self, value: int) -> int:
        playbook_type = self.context.get('playbook_type')
        if playbook_type == PlaybookType.FOOTBALL:
            if value not in (TeamType.OFFENCE, TeamType.KICKOFF, TeamType.PUNT, TeamType.FIELD_GOAL_OFF):
                raise serializers.ValidationError(
                    _('Для плейбука с типом "футбол" тип первой команды должен быть: надение, пробитие кикофа, пробитие панта, пробитие филдгола.')
                )
        if playbook_type == PlaybookType.FLAG:
            if value != TeamType.OFFENCE:
                raise serializers.ValidationError(
                    _('Для плейбука с типом "флаг-футбол" тип первой команды должен быть: надение.')
                )
        return value

    def validate_second_team(self, value: int) -> int:
        playbook_type = self.context.get('playbook_type')
        if playbook_type == PlaybookType.FOOTBALL:
            if value not in (TeamType.DEFENCE, TeamType.KICK_RET, TeamType.PUNT_RET, TeamType.FIELD_GOAl_DEF):
                raise serializers.ValidationError(
                    _('Для плейбука с типом "футбол" тип второй команды должен быть: защита, возврат кикофа, возврат панта, защита от филдгола.')
                )
        if playbook_type == PlaybookType.FLAG:
            if value != TeamType.OFFENCE:
                raise serializers.ValidationError(
                    _('Для плейбука с типом "флаг-футбол" тип второй команды должен быть: защита.')
                )
        return value

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        first_team = data.get('first_team', None)
        second_team = data.get('second_team', None)
        first_team_position = data.get('first_team_position', None)
        if first_team is None:
            if first_team_position:
                raise serializers.ValidationError(
                    _('При отсутствии первой команды должно отсутствовать положение первой команды на поле.')
                )
            if second_team is not None:
                raise serializers.ValidationError(
                    _('При отсутствующей первой команде должна отсутствовать вторая команда.')
                )
        else:
            if first_team_position is None:
                raise serializers.ValidationError(
                    _('При наличии первой команды должно быть установлено её положение на поле.')
                )
        if first_team is not None and second_team is not None:
            if first_team == TeamType.OFFENCE and second_team != TeamType.DEFENCE:
                raise serializers.ValidationError(
                    _('Против команды нападения должна быть команда защиты. Сейчас "{second_team}".'
                      .format(second_team=TeamType(second_team).name.lower()))
                )
            if first_team == TeamType.KICKOFF and second_team != TeamType.KICK_RET:
                raise serializers.ValidationError(
                    _('Против команды пробития кикофа должна быть команда возврата кикофа. Сейчас "{second_team}".'
                      .format(second_team=TeamType(second_team).name.lower()))
                )
            if first_team == TeamType.PUNT and second_team != TeamType.PUNT_RET:
                raise serializers.ValidationError(
                    _('Против команды пробития панта должна быть команда возврата панта. Сейчас "{second_team}".'
                      .format(second_team=TeamType(second_team).name.lower()))
                )
            if first_team == TeamType.FIELD_GOAL_OFF and second_team != TeamType.FIELD_GOAl_DEF:
                raise serializers.ValidationError(
                    _('Против команды пробития филд-гола должна быть команда защиты от филд-гола. Сейчас "{second_team}".'
                      .format(second_team=TeamType(second_team).name.lower()))
                )
        return data


class PlaybookAccessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaybookAccessSettings
        fields = ('who_can_edit', 'who_can_see')


class PlaybookDetailSerializer(serializers.ModelSerializer, ValidateUUIDMixin):
    name = serializers.CharField(
        max_length=PLAYBOOK_NAME_MAX_LENGTH,
        error_messages={'max_length': _('Длина названия плейбука не должна превышать {max_length} символов.'
                                        .format(max_length=PLAYBOOK_NAME_MAX_LENGTH))}
    )

    schemes = SchemeSerializer(many=True, required=False)
    settings = PlaybookAccessSettingsSerializer(many=False, required=True)

    class Meta:
        model = Playbook
        fields = ('pk', 'uuid', 'settings', 'team', 'name', 'playbook_type', 'info', 'created_at', 'updated_at', 'schemes')

    def create(self, validated_data: dict[str, Any]) -> 'Playbook':
        playbook_settings_data = validated_data.pop('settings')
        schemes_data = validated_data.pop('schemes', [])
        playbook = Playbook.objects.create(**validated_data)
        playbook_settings = PlaybookAccessSettings(playbook=playbook, **playbook_settings_data)
        playbook_settings.save()
        for scheme_data in schemes_data:
            figures_data = scheme_data.pop('figures', [])
            labels_data = scheme_data.pop('labels', [])
            pencil_lines_data = scheme_data.pop('pencil_lines', [])
            players_data = scheme_data.pop('players', [])
            scheme = Scheme.objects.create(playbook=playbook, **scheme_data)

            figures_lst = [Figure(scheme=scheme, **data) for data in figures_data]
            labels_lst = [Label(scheme=scheme, **data) for data in labels_data]
            pencil_lines_lst = [PencilLine(scheme=scheme, **data) for data in pencil_lines_data]
            if figures_lst:
                Figure.objects.bulk_create(figures_lst)
            if labels_lst:
                Label.objects.bulk_create(labels_lst)
            if pencil_lines_lst:
                PencilLine.objects.bulk_create(pencil_lines_lst)

            for player_data in players_data:
                actions_data = player_data.pop('actions', [])
                player = Player.objects.create(scheme=scheme, **player_data)
                for action_data in actions_data:
                    action_lines_data = action_data.pop('action_lines', [])
                    final_actions_data = action_data.pop('final_actions', [])
                    action = Action.objects.create(player=player, **action_data)

                    action_lines_lst = [ActionLine(action=action, **data) for data in action_lines_data]
                    final_actions_lst = [FinalAction(action=action, **data) for data in final_actions_data]
                    if action_lines_lst:
                        ActionLine.objects.bulk_create(action_lines_lst)
                    if final_actions_lst:
                        FinalAction.objects.bulk_create(final_actions_lst)
        return playbook

    def update(self, instance: 'Playbook', validated_data: dict[str, Any]) -> 'Playbook':
        return super().update(instance, validated_data)


class PlaybookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Playbook
        fields = ('pk', 'name', 'playbook_type', 'created_at', 'updated_at', 'team')


class CurrentUserTeamsWithPlaybooksSerializer(serializers.ModelSerializer):
    playbooks = PlaybookListSerializer(many=True, required=True)

    class Meta:
        model = Team
        fields = ('pk', 'name', 'playbooks')


