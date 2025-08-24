from django import template
from django.utils.translation import gettext
from django.utils.html import format_html

from ..forms import CustomLoginForm, CustomSignupForm, CustomResetPasswordForm, RestoreAccountForm

register = template.Library()


@register.inclusion_tag('accounts/modals/signup_modal.html')
def show_signup_modal():
    form = CustomSignupForm
    return {'form': form}


@register.inclusion_tag('accounts/modals/signin_modal.html')
def show_signin_modal():
    form = CustomLoginForm
    return {'form': form}


@register.inclusion_tag('accounts/modals/send_password_reset_email_modal.html')
def show_send_password_reset_email_modal():
    form = CustomResetPasswordForm
    return {'form': form}


@register.inclusion_tag('accounts/modals/send_restore_account_email_modal.html')
def show_send_restore_account_email_modal():
    return {'form': RestoreAccountForm}
