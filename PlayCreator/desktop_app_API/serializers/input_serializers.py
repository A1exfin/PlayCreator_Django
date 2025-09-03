from typing import Any

from django.core.validators import FileExtensionValidator
from rest_framework import serializers

from teams.models import Team
from .base_playbook_serializer import (PlaybookDetailSerializer, PlaybookAccessSettingsSerializer, SchemeSerializer,
                                       FigureSerializer, LabelSerializer, PencilLineSerializer, PlayerSerializer,
                                       ActionSerializer, ActionLineSerializer, FinalActionSerializer)

from playbooks.models import (Playbook, PlaybookAccessSettings, Scheme, Player, Action, ActionLine, FinalAction,
                              Figure, Label, PencilLine)


__all__ = ('PlaybookDetailInputSerializer', 'PlaybookListSerializer', 'CurrentUserTeamsWithPlaybooksSerializer')


class FinalActionInputSerializer(FinalActionSerializer):
    pass


class ActionLineInputSerializer(ActionLineSerializer):
    pass


class ActionInputSerializer(ActionSerializer):
    action_lines = ActionLineInputSerializer(many=True, required=True)
    final_actions = FinalActionInputSerializer(many=True, required=True)


class PlayerInputSerializer(PlayerSerializer):
    actions = ActionInputSerializer(many=True, required=False)


class PencilInputLineSerializer(PencilLineSerializer):
    pass


class LabelInputSerializer(LabelSerializer):
    pass


class FigureInputSerializer(FigureSerializer):
    pass


class SchemeInputSerializer(SchemeSerializer):
    players = PlayerInputSerializer(many=True, required=False)
    figures = FigureInputSerializer(many=True, required=False)
    labels = LabelInputSerializer(many=True, required=False)
    pencil_lines = PencilInputLineSerializer(many=True, required=False)

    image = serializers.ImageField(
        required=True, allow_null=False,
        validators=FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])
    )

    class Meta:
        model = Scheme
        fields = ('pk', 'uuid', 'name', 'row_index', 'zoom', 'view_point_x', 'view_point_y',
                  'first_team', 'second_team', 'first_team_position', 'note', 'image',
                  'figures', 'labels', 'pencil_lines', 'players', )


class PlaybookInputAccessSettingsSerializer(PlaybookAccessSettingsSerializer):
    pass


class PlaybookDetailInputSerializer(PlaybookDetailSerializer):
    schemes = SchemeInputSerializer(many=True, required=False)
    settings = PlaybookInputAccessSettingsSerializer(many=False, required=True)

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