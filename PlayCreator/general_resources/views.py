from django.http import JsonResponse
from django.shortcuts import render
from django.utils.translation import gettext as _


def to_many_requests_view(request, exception=None):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': [_('Слишком частые запросы. Попробуйте снова через несколько минут.')]}, status=429)
    return render(request, 'accounts/429.html', status=429)


def app(request):
    # messages.add_message(request, messages.ERROR, 'Ошибка! Срок действия ссылки истёк.', extra_tags="warning-modal")
    return render(request, 'teams/app.html', context={'title': _('Play Creator')})