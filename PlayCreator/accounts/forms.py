from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
from django.utils.timezone import now
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError

from cities_light.models import Country, City
from django_select2.forms import ModelSelect2Widget
from allauth.account.forms import ChangePasswordForm
from allauth.account.forms import LoginForm, SignupForm, ResetPasswordForm

from Config.settings import ACCOUNT_AUTHENTICATION_METHOD
from .models import Profile, ProfilePrivacySettings


class CustomLoginForm(LoginForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if ACCOUNT_AUTHENTICATION_METHOD == 'username':
            self.fields['login'].widget.attrs.update({
                'class': 'form-control rounded-3',
                'placeholder': _('Username'),
            })
        elif ACCOUNT_AUTHENTICATION_METHOD == 'email':
            self.fields['login'].widget.attrs.update({
                'class': 'form-control rounded-3',
                'placeholder': _('Email'),
            })
        elif ACCOUNT_AUTHENTICATION_METHOD == 'username_email':
            self.fields['login'].widget.attrs.update({
                'class': 'form-control rounded-3',
                'placeholder': _('Username or E-mail'),
            })
            self.fields['login'].label = _('Username or email')
        self.fields['password'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': _('Password')
        })
        self.fields['password'].label = _('Password')

        self.fields['remember'].widget.attrs.update({
            'class': 'form-check-input',
            'type': 'checkbox',
            'role': 'switch',
            'id': 'rememberCheckBox'
        })
        self.fields['remember'].initial = True


class CustomSignupForm(SignupForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': _('Username')
        })
        self.fields['email'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': _('Email address')
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': _('Password')
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': _('Password (again)')
        })


class CustomResetPasswordForm(ResetPasswordForm):
    def __init__(self):
        super(CustomResetPasswordForm, self).__init__()
        self.fields['email'].widget.attrs.update({
            "type": "email",
            'class': 'form-control rounded-3',
            "placeholder": _("Email address"),
            "autocomplete": "email",
        })


class CustomChangePasswordForm(ChangePasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['oldpassword'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '',
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': '',
        })


class ProfileEditionForm(forms.ModelForm):
    username = forms.CharField(label=_('Псевдоним'), max_length=150, validators=[UnicodeUsernameValidator()], required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(label=_('Имя'), max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label=_('Фамилия'), max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    country = forms.ModelChoiceField(
        queryset=Country.objects.all(),
        label=_('Страна'),
        widget=ModelSelect2Widget(model=Country,
                                  search_fields=['name__icontains',
                                                 'alternate_names__icontains'],
                                  attrs={'class': 'form-control', 'data-placeholder': _('Выберите страну')}
                                  ),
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
                                  attrs={'class': 'form-control', 'data-placeholder': _('Выберите город')}
                                  ),
        required=False,
    )

    class Meta:
        model = Profile
        fields = ('username', 'avatar', 'first_name', 'last_name', 'sex', 'phone_number', 'birth_date', 'country', 'city', 'slug')
        widgets = {
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control form-control-sm', 'type': 'file'}),
            'sex': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.user:
            self.fields['username'].initial = self.instance.user.username
            self.fields['avatar'].initial = self.instance.avatar
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['sex'].initial = self.instance.sex
            self.fields['phone_number'].initial = self.instance.phone_number
            self.fields['birth_date'].initial = self.instance.birth_date
            self.fields['country'].initial = self.instance.country
            self.fields['city'].initial = self.instance.city
            self.fields['slug'].initial = self.instance.slug

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            profile.user.username = self.cleaned_data['username']
            profile.user.first_name = self.cleaned_data['first_name']
            profile.user.last_name = self.cleaned_data['last_name']
            profile.user.save()
        return profile

    def clean_birth_date(self):
        birth_date = self.cleaned_data['birth_date']
        max_age = 150
        if birth_date:
            min_date = now().date() - timedelta(days=max_age * 365)
            if birth_date < min_date:
                raise ValidationError(_(f'Возраст не должен превышать {max_age} лет.'))
        return birth_date


class ProfilePrivacySettingsForm(forms.ModelForm):
    class Meta:
        model = ProfilePrivacySettings
        fields = ('email_visibility', 'phone_number_visibility', 'birth_date_visibility')
        widgets = {
            'email_visibility': forms.Select(attrs={'class': 'form-select'}),
            'phone_number_visibility': forms.Select(attrs={'class': 'form-select'}),
            'birth_date_visibility': forms.Select(attrs={'class': 'form-select'}),
        }


class EmailManagementForm(forms.Form):
    email = forms.ChoiceField(
        label=_('С вашей учетной записью связаны следующие адреса электронной почты'),
        choices=list(),
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user_emails = list(user.emailaddress_set.all())
        choices = []
        checked = None
        verified_emails = []
        primary_email = None
        for i, email_obj in enumerate(user_emails):
            choices.append((email_obj.email, email_obj.email))
            if email_obj.verified:
                verified_emails.append(email_obj.email)
            if email_obj.primary:
                checked = i
                primary_email = email_obj.email
        self.fields['email'].choices = choices
        if checked:
            self.fields['email'].initial = self.fields['email'].choices[checked][0]
        self.fields['email'].widget.attrs.update({
            'verified_emails': verified_emails,
            'primary_email': primary_email
        })


class RestoreAccountForm(forms.Form):
    email = forms.EmailField(label=_('Email'), max_length=150, required=True,
                             widget=forms.TextInput(attrs={'class': 'form-control rounded-3',
                                                           'type': 'email',
                                                           'placeholder': _('Email')}))
