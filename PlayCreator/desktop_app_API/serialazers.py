from rest_framework import serializers
from django.utils.translation import gettext as _

from teams.models import Team
from playbooks.models import Playbook, PlaybookAccessSettings, Scheme, Player, Line, FinalActionArrow, FinalActionLine,\
    Ellipse, Rectangle, Label, PencilLine, ActionType, TeamType
from .validators import validate_x, validate_y, validate_first_team_position, \
    validate_hex_color, validate_opacity_hex_value, validate_width, validate_height, validate_figure_border_and_fill


class EllipseSerializer(serializers.ModelSerializer):
    border_thickness = serializers.IntegerField(min_value=2, max_value=6,
                                                error_messages={'min_value': _('Минимальная толщина линии 2.'),
                                                                'max_value': _('Максимальная толщина линии 6.'),
                                                                })

    class Meta:
        model = Ellipse
        fields = ('pk', 'x', 'y', 'width', 'height', 'border', 'border_thickness', 'border_color',
                  'fill', 'fill_opacity', 'fill_color', )

    def validate_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_border_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate_fill_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate_fill_opacity(self, value):
        opacity = validate_opacity_hex_value(value)
        return opacity

    def validate(self, data):
        playbook_type = self.context.get('playbook_type', None)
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


class RectangleSerializer(serializers.ModelSerializer):
    border_thickness = serializers.IntegerField(min_value=2, max_value=6,
                                                error_messages={'min_value': _('Минимальная толщина линии 2.'),
                                                                'max_value': _('Максимальная толщина линии 6.'),
                                                                })

    class Meta:
        model = Rectangle
        fields = ('pk', 'x', 'y', 'width', 'height', 'border', 'border_thickness', 'border_color',
                  'fill', 'fill_opacity', 'fill_color', )

    def validate_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_border_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate_fill_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate_fill_opacity(self, value):
        opacity = validate_opacity_hex_value(value)
        return opacity

    def validate(self, data):
        playbook_type = self.context.get('playbook_type', None)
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


class LabelSerializer(serializers.ModelSerializer):
    font_size = serializers.IntegerField(min_value=8, max_value=36,
                                         error_messages={'min_value': _('Минимальный размер шрифта 8.'),
                                                         'max_value': _('Максимальный размер шрифта 36.'),
                                                         })

    class Meta:
        model = Label
        fields = ('pk', 'text', 'font_type', 'font_size', 'font_bold', 'font_italic', 'font_underline', 'font_color',
                  'x', 'y', 'width', 'height', )

    def validate_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_font_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate(self, data):
        playbook_type = self.context.get('playbook_type', None)
        x = data.get('x')
        y = data.get('y')
        width = data.get('width')
        height = data.get('height')
        validate_width(width, x, playbook_type)
        validate_height(height, y, playbook_type)
        return data


class PencilLineSerializer(serializers.ModelSerializer):
    thickness = serializers.IntegerField(min_value=2, max_value=6,
                                         error_messages={'min_value': _('Минимальная толщина линии 2.'),
                                                         'max_value': _('Максимальная толщина линии 6.'),
                                                         })

    class Meta:
        model = PencilLine
        fields = ('pk', 'x1', 'y1', 'x2', 'y2', 'thickness', 'color', )

    def validate_x1(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y1(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_x2(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y2(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_color(self, value):
        color = validate_hex_color(value)
        return color


class LineSerializer(serializers.ModelSerializer):
    thickness = serializers.IntegerField(min_value=2, max_value=6,
                                         error_messages={'min_value': _('Минимальная толщина линии 2.'),
                                                         'max_value': _('Максимальная толщина линии 6.'),
                                                         })

    class Meta:
        model = Line
        fields = ('pk', 'x1', 'y1', 'x2', 'y2', 'action_number', 'thickness', 'color', 'action_type', )

    def validate_x1(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y1(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_x2(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y2(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_color(self, value):
        color = validate_hex_color(value)
        return color


class FinalActionArrowSerializer(serializers.ModelSerializer):
    angle = serializers.FloatField(min_value=0, max_value=360,
                                   error_messages={
                                       'min_value': _('Минимальное значение угла поворота 0 градусов.'),
                                       'max_value': _('Максимальное значение угла поворота 360 градусов.'),
                                   })
    line_thickness = serializers.IntegerField(min_value=2, max_value=6,
                                              error_messages={'min_value': _('Минимальная толщина линии 2.'),
                                                              'max_value': _('Максимальная толщина линии 6.'),
                                                              })

    class Meta:
        model = FinalActionArrow
        fields = ('pk', 'x', 'y', 'angle', 'line_thickness', 'color', 'action_number', 'action_type', )

    def validate_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_action_type(self, value):
        if value != ActionType.ROUTE:
            raise serializers.ValidationError(_('Неправильный тип действия.'))
        return value

    def validate_line_color(self, value):
        color = validate_hex_color(value)
        return color


class FinalActionLineSerializer(serializers.ModelSerializer):
    angle = serializers.FloatField(min_value=0, max_value=360,
                                   error_messages={
                                       'min_value': _('Минимальное значение угла поворота 0 градусов.'),
                                       'max_value': _('Максимальное значение угла поворота 360 градусов.'),
                                     })
    line_thickness = serializers.IntegerField(min_value=2, max_value=6,
                                              error_messages={
                                                  'min_value': _('Минимальная толщина линии 2.'),
                                                  'max_value': _('Максимальная толщина линии 6.'),
                                              })

    class Meta:
        model = FinalActionLine
        fields = ('pk', 'x', 'y', 'angle', 'line_thickness', 'color', 'action_number', 'action_type', )

    def validate_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_action_type(self, value):
        if value != ActionType.BLOCK:
            raise serializers.ValidationError(_('Неправильный тип действия.'))
        return value

    def validate_line_color(self, value):
        color = validate_hex_color(value)
        return color


class PlayerSerializer(serializers.ModelSerializer):
    lines = LineSerializer(many=True, required=False)
    final_action_arrows = FinalActionArrowSerializer(many=True, required=False)
    final_action_lines = FinalActionLineSerializer(many=True, required=False)

    class Meta:
        model = Player
        fields = ('pk', 'x', 'y', 'team_type', 'player_position', 'current_action_number',
                  'text', 'text_color', 'player_color', 'fill_type', 'symbol_type',
                  'lines', 'final_action_arrows', 'final_action_lines')

    def validate_x(self, value):#########################################
        player_size = 20
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value + player_size, playbook_type)
        return value

    def validate_y(self, value):#######################################################
        player_size = 20
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value + player_size, playbook_type)
        return value

    def validate_player_position(self, value):   ##########################################################################
        return value

    def validate_text_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate_player_color(self, value):
        color = validate_hex_color(value)
        return color

    def validate(self, data):
        team_type = data.get('type')
        fill_type = data.get('fill_type')
        symbol_type = data.get('symbol_type')
        if team_type in (TeamType.OFFENCE, TeamType.OFFENCE_ADD, TeamType.KICKOFF,
                         TeamType.PUNT_KICK, TeamType.FIELD_GOAL_OFF) and symbol_type is not None:
            raise serializers.ValidationError(_('Для игроков команд нападения, пробития кикофа, пробития панта, и пробития филд-гола символ должен быть None.'))
        if team_type in (TeamType.DEFENCE, TeamType.KICK_RET, TeamType.PUNT_RET, TeamType.FIELD_GOAl_DEF) \
                and fill_type is not None:
            raise serializers.ValidationError(_('Для игроков команд защиты, возврата кикофа, возврата панта и защиты от филд-гола заливка должна быть None.'))
        return data


class SchemeSerializer(serializers.ModelSerializer):
    players = PlayerSerializer(many=True, required=False)
    rectangles = RectangleSerializer(many=True, required=False)
    ellipses = EllipseSerializer(many=True, required=False)
    labels = LabelSerializer(many=True, required=False)
    pencil_lines = PencilLineSerializer(many=True, required=False)

    class Meta:
        model = Scheme
        fields = ('pk', 'name', 'row_number', 'view_point_x', 'view_point_y',
                  'first_team_placed', 'second_team_placed', 'first_team_position',
                  'rectangles', 'ellipses', 'labels', 'pencil_lines', 'players', )

    def validate_view_point_x(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_view_point_y(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_first_team_position(self, value):
        playbook_type = self.context.get('playbook_type', None)
        validate_first_team_position(value, playbook_type)
        return value

    def validate_first_team_placed(self, value):#############################################
        return value


    def validate_second_team_placed(self, value):##############################################
        return value

    def validate(self, data):#############################################################
        first_team = data.get('first_team_placed')
        second_team = data.get('second_team_placed')
        return data

class PlaybookAccessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaybookAccessSettings
        fields = ('who_can_edit', 'who_can_see')


class PlaybookDetailSerializer(serializers.ModelSerializer):
    schemes = SchemeSerializer(many=True, required=False)
    settings = PlaybookAccessSettingsSerializer(many=False, required=True)

    class Meta:
        model = Playbook
        fields = ('pk', 'settings', 'team', 'name', 'type', 'info', 'created_at', 'updated_at', 'schemes')

    def create(self, validated_data):
        playbook_settings_data = validated_data.pop('settings')
        schemes_data = validated_data.pop('schemes', [])
        playbook = Playbook.objects.create(**validated_data)
        playbook_settings = PlaybookAccessSettings(playbook=playbook, **playbook_settings_data)
        playbook_settings.save()
        for scheme_data in schemes_data:
            rectangles_data = scheme_data.pop('rectangles', [])
            ellipses_data = scheme_data.pop('ellipses', [])
            labels_data = scheme_data.pop('labels', [])
            pencil_lines_data = scheme_data.pop('pencil_lines', [])
            players_data = scheme_data.pop('players', [])
            scheme = Scheme.objects.create(playbook=playbook, **scheme_data)

            rectangles_lst = [Rectangle(scheme=scheme, **data) for data in rectangles_data]
            ellipses_lst = [Ellipse(scheme=scheme, **data) for data in ellipses_data]
            labels_lst = [Label(scheme=scheme, **data) for data in labels_data]
            pencil_lines_lst = [PencilLine(scheme=scheme, **data) for data in pencil_lines_data]
            if rectangles_lst:
                Rectangle.objects.bulk_create(rectangles_lst)
            if ellipses_lst:
                Ellipse.objects.bulk_create(ellipses_lst)
            if labels_lst:
                Label.objects.bulk_create(labels_lst)
            if pencil_lines_lst:
                PencilLine.objects.bulk_create(pencil_lines_lst)

            for player_data in players_data:
                lines_data = player_data.pop('lines', [])
                f_action_arrows_data = player_data.pop('final_action_arrows', [])
                f_action_lines_data = player_data.pop('final_action_lines', [])
                player = Player.objects.create(scheme=scheme, **player_data)

                lines_lst = [Line(player=player, **data) for data in lines_data]
                f_action_arrows_lst = [FinalActionArrow(player=player, **data) for data in f_action_arrows_data]
                f_action_lines_lst = [FinalActionArrow(player=player, **data) for data in f_action_lines_data]

                if lines_lst:
                    Line.objects.bulk_create(lines_lst)
                if f_action_arrows_lst:
                    FinalActionArrow.objects.bulk_create(f_action_arrows_lst)
                if f_action_lines_lst:
                    FinalActionLine.objects.bulk_create(f_action_lines_lst)

        return playbook

    def update(self, instance, validated_data):
        return super().update(instance, validated_data)


class PlaybookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Playbook
        fields = ('pk', 'name', 'type', 'created_at', 'updated_at', 'team')


class CurrentUserTeamsWithPlaybooksSerializer(serializers.ModelSerializer):
    playbooks = PlaybookListSerializer(many=True, required=True)

    class Meta:
        model = Team
        fields = ('pk', 'name', 'playbooks')


