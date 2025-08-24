import re

from django.core.signing import TimestampSigner
from django.urls import reverse
from django.core.mail import send_mail
from django.utils.translation import gettext as _

from Config import settings


def get_directory_path(instance, filename) -> str:
    return f'users/user_{instance.user.id}/avatars/{filename}'


def normalize_phone_number(phone_number: str) -> str:
    pattern = r'^(?:\+7|8|7)?\s*\-?\s*\(?([\d]{3})\)?\s*\-?\s*([\d]{3})\s*\-?\s*([\d]{2})\s*\-?\s*([\d]{2})$'
    m = re.fullmatch(pattern, phone_number)
    code, part1, part2, part3 = m.groups()
    normalized_phone_number = f'8-{code}-{part1}-{part2}-{part3}'
    return normalized_phone_number


def send_restore_account_email(request, user_id, email, message):
    signer = TimestampSigner()
    signed_user_id = signer.sign(user_id)
    restore_link = request.build_absolute_uri(
        reverse('accounts:restore_account', kwargs={'signed_id': signed_user_id})
    )
    send_mail(
        subject=_('Восстановление аккаунта'),
        message=message + f'\n{restore_link}',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )

