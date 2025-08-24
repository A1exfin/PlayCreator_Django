from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect, HttpResponseForbidden
from django.urls import reverse
from django.utils.translation import gettext as _

from general_resources.services import is_ajax
from .services import is_team_head, is_team_management
from teams.models import Team


class TeamHeadStatusRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            if is_ajax(request):
                return JsonResponse({'success': False, 'redirect_url': reverse('app') + '?modal=signin'}, status=302)
            return HttpResponseRedirect(reverse('account_login'))
        team_slug = kwargs.get('team_slug')
        team_id = Team.objects.filter(slug=team_slug).values_list('pk', flat=True).first()
        if not is_team_head(request.user, team_id):
            if is_ajax(request):
                return JsonResponse({'success': False, 'message': _('У вас нет необходимых прав.')})
            messages.add_message(request, messages.ERROR, _('У вас нет необходимых прав.'), extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        return super().dispatch(request, *args, **kwargs)


class TeamManagementStatusRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            if is_ajax(request):
                return JsonResponse({'success': False, 'redirect_url': reverse('app') + '?modal=signin'}, status=302)
            return HttpResponseRedirect(reverse('account_login'))
        team_slug = kwargs.get('team_slug')
        team_id = Team.objects.filter(slug=team_slug).values_list('pk', flat=True).first()
        if not is_team_management(request.user, team_id):
            if is_ajax(request):
                return JsonResponse({'success': False, 'message': _('У вас нет необходимых прав.')})
            messages.add_message(request, messages.ERROR, _('У вас нет необходимых прав.'), extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        return super().dispatch(request, *args, **kwargs)