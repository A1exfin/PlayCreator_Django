from django import template
from ..models import Profile

register = template.Library()


@register.inclusion_tag('accounts/user_drop_menu.html', takes_context=True)
def show_profile_drop_menu(context):
    user = context['request'].user
    user_profile = Profile.objects.filter(user=user).only('avatar', 'slug')[0]
    return {'user': user, 'user_profile': user_profile}