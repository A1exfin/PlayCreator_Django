from time import sleep

from cities_light.models import City
from django.contrib.auth.models import User, AnonymousUser
from django.contrib import messages
from django.db import transaction
from django.db.models import F, Value
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils.text import slugify
from django.utils.translation import gettext as _
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin

from Config import settings
from general_resources.services import get_eng_translite_str
from notifications.services import send_team_disbanded_notifications, NotificationsCountCache
from interaction_with_team.mixins import TeamHeadStatusRequiredMixin
from .models import Team, UserTeamMembership
from .forms import TeamCreateUpdateForm, UserTeamMembershipEditForm


class TeamsListView(ListView):
    template_name = 'teams/teams_list.html'
    context_object_name = 'teams'
    extra_context = {'title': _('Список команд')}

    def get_queryset(self, *args, **kwargs):
        queryset = Team.objects.all().only('slug', 'name')
        return queryset


class TeamProfileView(DetailView):
    model = Team
    template_name = 'teams/team_profile.html'
    slug_url_kwarg = 'team_slug'
    context_object_name = 'team'
    extra_context = {'title': _('Профиль команды:')}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        team = context['team']
        # team.type_display = dict(Team.TEAM_TYPE).get(team.type, team.type)

        # Список пользователей, которые находятся в команде
        users_in_team_with_info = team.users.filter(is_active=True). \
            select_related('profile').\
            only('username', 'first_name', 'last_name', 'profile__slug').\
            annotate(status=F('user_memb__status'), positions=F('user_memb__positions'), number=F('user_memb__number'))
        for user in users_in_team_with_info:
            user.status_display = UserTeamMembership.Status(user.status).label
            user.status_dev = UserTeamMembership.Status(user.status).name
        context['users_in_team_with_info'] = users_in_team_with_info

        # Список пользователей, отправивших заявки на вступление в команду. Для отображения сообщения о том, что заявка пользователя на рассмотрении
        requesters = User.objects.filter(requests_requester__team=team, requests_requester__is_accepted=None)
        context['requesters'] = requesters

        # Список пользователей, приглашённых в команду. Для отображения сообщения о том, что пользователю отправлено уведомление
        invitees = User.objects.filter(invitations_invitee__team=team, invitations_invitee__is_accepted=None)
        context['invitees'] = invitees

        # Статус в команде текущего пользователя. Для отрисовки на шаблоне кнопок управления командой
        user = self.request.user
        if not isinstance(user, AnonymousUser):
            current_user_status = user.user_memb.filter(team=team).values_list('status', flat=True).first()
            if current_user_status:
                context['current_user_status'] = UserTeamMembership.Status(current_user_status).name
        return context


class TeamCreateView(LoginRequiredMixin, CreateView):
    form_class = TeamCreateUpdateForm
    template_name = 'teams/create_team.html'
    extra_context = {'title': _('Создание команды')}

    def form_valid(self, form):
        # if settings.DEBUG:
        #     sleep(12)
        team = form.save(commit=False)
        user_creator = self.request.user
        saved_logo = team.logo
        team.logo = None
        team.slug = slugify(get_eng_translite_str(team.name))
        team.save()
        # Это для того что бы сохранить лого команды в папку "team_id" (id получаем после комита в БД)
        if saved_logo:
            team.logo = saved_logo
            team.save()
        UserTeamMembership.objects.create(user=user_creator, team=team, status=UserTeamMembership.Status.HEAD)
        return JsonResponse({'success': True, 'redirect_url': team.get_absolute_url()})

    def form_invalid(self, form):
        return JsonResponse({'success': False, 'errors': form.errors})


class TeamDeleteViewStatus(TeamHeadStatusRequiredMixin, View):
    success_url = 'teams_list'

    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        team_slug = kwargs.get('team_slug')
        # if settings.DEBUG:
        #     sleep(2)
        #     return JsonResponse({'success': True, 'message': _(f'Команда "{team_slug}" расформирована.'), 'redirect_url': reverse(self.success_url)})
        #     return JsonResponse({'success': False, 'message': _('Ошибка')})
        current_user = request.user
        team = get_object_or_404(Team, slug=team_slug, team_memb__user=current_user, team_memb__status=UserTeamMembership.Status.HEAD)
        team_name = team.name
        team_players = team.users.all().exclude(pk=current_user.pk)
        send_team_disbanded_notifications(team_players, current_user, team.name)

        notifications_cache = NotificationsCountCache()
        for team_player in team_players:
            transaction.on_commit(lambda user_id=team_player.pk: notifications_cache.increase_count_by_one(user_id))
        team.delete()
        # print(f'{1/0}')
        return JsonResponse({'success': True,
                             'message': _('Команда "{team}" расформирована.'.format(team=team_name)),
                             'redirect_url': reverse(self.success_url)})


class TeamEditView(TeamHeadStatusRequiredMixin, UpdateView):
    model = Team
    form_class = TeamCreateUpdateForm
    template_name = 'teams/team_profile_edit.html'
    slug_url_kwarg = 'team_slug'
    extra_context = {'title': _('Редактирование профиля команды: ')}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        return form

    def form_valid(self, form):
        # if settings.DEBUG:
        #     sleep(2)
        team = form.save()
        return JsonResponse({'success': True, 'redirect_url': team.get_absolute_url()})

    def form_invalid(self, form):
        # if settings.DEBUG:
        #     sleep(2)
        return JsonResponse({'success': False, 'errors': form.errors})