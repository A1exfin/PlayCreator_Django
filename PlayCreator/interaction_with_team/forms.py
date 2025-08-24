from django import forms
from django.contrib.auth import get_user_model
from teams.models import UserTeamMembership


class EditPlayerInfoForm(forms.ModelForm):
    class Meta:
        model = UserTeamMembership
        fields = ['status', 'positions', 'number']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'positions': forms.TextInput(attrs={'class': 'form-control'}),
            'number': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, current_user=None, team=None, **kwargs):
        edited_membership = kwargs.get('instance')
        edited_membership_number = edited_membership.number
        edited_player = edited_membership.user
        super().__init__(*args, **kwargs)
        if current_user and current_user == edited_player:
            self.fields.pop('status')
            self.initial.pop('status')
        if current_user and team:
            if 'status' in self.fields:
                # Отображение в форме доступных статусов, в зависимости от статуса текущего пользователя
                if current_user.user_memb.get(team=team).status == UserTeamMembership.Status.COACH:
                    self.fields['status'].choices = [status_tuple for status_tuple in UserTeamMembership.Status.choices if status_tuple[0] not in (UserTeamMembership.Status.HEAD, UserTeamMembership.Status.COACH)]
                elif current_user.user_memb.get(team=team).status == UserTeamMembership.Status.HEAD:
                    self.fields['status'].choices = UserTeamMembership.Status
            # Отображение в форме доступных номеров
            busy_numbers = UserTeamMembership.objects.filter(team=team)\
                .values_list('number', flat=True).exclude(number=None).exclude(number=edited_membership_number)
            available_numbers = [number_tuple for number_tuple in UserTeamMembership.PLAYER_NUMBERS if number_tuple[0] not in busy_numbers]
            self.fields['number'].choices = available_numbers
