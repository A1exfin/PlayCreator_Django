from django import forms
from django.utils.translation import gettext as _

from django_select2.forms import ModelSelect2Widget

from .models import Team, UserTeamMembership
from cities_light.models import Country, City


class TeamCreateUpdateForm(forms.ModelForm):
    # type = forms.ChoiceField(label=_('Тип команды'),
    #                          choices=Team.TEAM_TYPE,
    #                          required=True,
    #                          initial=Team.TEAM_TYPE[0],
    #                          widget=forms.Select(choices=Team.TEAM_TYPE, attrs={'class': 'form-select'}))
    country = forms.ModelChoiceField(
        queryset=Country.objects.all(),
        label=_('Страна'),
        widget=ModelSelect2Widget(model=Country,
                                  search_fields=['name__icontains',
                                                 'alternate_names__icontains'],
                                  attrs={'class': 'form-control', 'data-placeholder': 'Выберите страну'}),
        required=False,
    )
    city = forms.ModelChoiceField(
        queryset=City.objects.all(),
        label=_('Город'),
        widget=ModelSelect2Widget(model=City,
                                  search_fields=['name__icontains',
                                                 'alternate_names__icontains'],
                                  dependent_fields={'country': 'country'},
                                  max_results=500,
                                  attrs={'class': 'form-control', 'data-placeholder': 'Выберите город'}),
        required=False,
    )

    class Meta:
        model = Team
        fields = ['name', 'logo', 'country', 'city', 'info']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control form-control-sm', 'type': 'file'}),
            # 'type': forms.Select(choices=Team.TEAM_TYPE, attrs={'class': 'form-select'}),
            'info': forms.Textarea(attrs={'class': 'form-control', 'rows': 5})
        }


class UserTeamMembershipEditForm(forms.ModelForm):
    model = UserTeamMembership
    fields = ('status', 'number', 'positions')