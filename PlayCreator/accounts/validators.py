import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


def validate_phone_number(phone_number: str) -> str:
    pattern = r'^(?:\+7|8|7)?\s*\-?\s*\(?([\d]{3})\)?\s*\-?\s*([\d]{3})\s*\-?\s*([\d]{2})\s*\-?\s*([\d]{2})$'
    m = re.fullmatch(pattern, phone_number)
    if not m:
        raise ValidationError(_('Введите корректный номер телефона.'))
    return phone_number

