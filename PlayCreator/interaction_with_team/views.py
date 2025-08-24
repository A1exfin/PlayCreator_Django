from time import sleep

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.http import JsonResponse, Http404
from django.views import View
from django.utils.translation import gettext as _
from django.views.generic import DeleteView, UpdateView

from Config import settings
from notifications.services import send_kick_out_notification_for_kicked_user, \
    send_kick_out_notifications_for_team_management, NotificationsCountCache, send_leave_team_notifications, \
    send_new_head_notification_for_players, send_new_head_notification_for_new_head
from .forms import EditPlayerInfoForm
from .models import Invitation, RequestToJoin
from teams.models import Team, UserTeamMembership
from .services import is_team_head, is_team_coach, is_team_management, is_user_in_team, \
    is_user_have_actual_invitation_in_team, is_user_have_actual_request_to_team
from .mixins import TeamManagementStatusRequiredMixin


class InviteUserView(TeamManagementStatusRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(2)
        #     return JsonResponse({'success': True, 'message': _('Приглашение отправлено.')})
        #     return JsonResponse({'success': False, 'message': _('Приглашение НЕ отправлено.')})
        invitee_profile_slug = kwargs.get('profile_slug')
        team_slug = kwargs.get('team_slug')
        inviter = request.user
        team = get_object_or_404(Team, slug=team_slug, team_memb__user=inviter, team_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                                                       UserTeamMembership.Status.COACH))
        invitee = get_object_or_404(get_user_model(), profile__slug=invitee_profile_slug)
        if not is_user_in_team(invitee, team):
            if not is_user_have_actual_invitation_in_team(invitee, team) and not is_user_have_actual_request_to_team(invitee, team):
                # Когда создаётся приглашение в команду (Invitation) с помощью сигнала срабатывает функция
                # create_invite_notification, которая находится в notifications/signals.
                # Эта функция создаёт уведомление для игрока, которого пригласили команду.
                Invitation.objects.create(inviter=inviter, invitee=invitee, team=team)

                notifications_cache = NotificationsCountCache()
                transaction.on_commit(lambda user_id=invitee.pk: notifications_cache.increase_count_by_one(user_id))

                response = {'success': True,
                            'message': _('Приглашение в команду "{team}" отправлено пользователю {invitee}.'.format(team=team.name, invitee=invitee.username))}
            else:
                response = {'success': False,
                            'message': _('Пользователь {invitee} уже приглашен в команду "{team}", либо отправил заявку на вступление в эту комнаду.'.format(invitee=invitee.username, team=team.name))}
        else:
            response = {'success': False,
                        'message': _('Пользователь уже в состоит в команде "{team}".'.format(team=team.name))}
        return JsonResponse(response)


class RequestToJoinView(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        team_slug = kwargs.get('team_slug')
        # if settings.DEBUG:
        #     sleep(2)
        #     return JsonResponse({'success': True, 'message': _('Запрос на присоединение к команде "{team_slug}" отправлен.'.format(team_slug=team_slug))})
        #     return JsonResponse({'success': False, 'message': _('Ошибка при отправке запроса на вступление в команду "{team_slug}"'.format(team_slug=team_slug))})
        team = get_object_or_404(Team, slug=team_slug)
        requester = request.user
        if not is_user_in_team(requester, team):
            if not is_user_have_actual_invitation_in_team(requester, team) and not is_user_have_actual_request_to_team(requester, team):
                head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD, UserTeamMembership.Status.COACH))
                request_to_join = RequestToJoin.objects.create(requester=requester, team=team)
                # Когда в запросе на присоединение к команде (request_to_join) изменяеся reviewers (m2m),
                # с помощью сигнала вызывается функция create_request_notification, которая находится в notifications/signals.
                # Эта функция создаёт уведомление, одно для всех руководителей команды, в которую игрок подал заявку.
                request_to_join.reviewers.add(*list(user for user in head_and_coaches))

                notifications_cache = NotificationsCountCache()
                for team_management_user in head_and_coaches:
                    transaction.on_commit(lambda user_id=team_management_user.pk: notifications_cache.increase_count_by_one(user_id))

                response = {'success': True,
                            'message': _('Запрос на присоединение к команде "{team}" отправлен.'.format(team=team.name))}
            else:
                response = {'success': False,
                            'message': _('Вам уже отправлено приглашение в команду "{team}", либо вы уже отправили заявку на вступление в эту команду.'.format(team=team.name))}
        else:
            response = {'success': False,
                        'message': _('Вы уже состоите в команде "{team}".'.format(team=team.name))}
        return JsonResponse(response)


class KickOutPlayerView(TeamManagementStatusRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        #  ситуация когда передаётся slug (с заменой на фронте) другой команды и оба игрока состоят в обеих командах и права совпадают
        team_slug = kwargs.get('team_slug')
        kicked_out_user_profile_slug = kwargs.get('profile_slug')
        # if settings.DEBUG:
        #     sleep(2)
        #     return JsonResponse({'success': True, 'message': _('Игрок {kicked_out_user} удалён из команды "{team}".'.format(kicked_out_user=kicked_out_user_profile_slug, team=team_slug))})
        #     return JsonResponse({'success': False, 'message': _('Ошибка')})
        current_user = request.user
        team = get_object_or_404(Team, slug=team_slug, users=current_user, team_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                                                  UserTeamMembership.Status.COACH))
        kicked_out_user = get_object_or_404(get_user_model(), profile__slug=kicked_out_user_profile_slug, user_memb__team=team)
        if is_team_head(current_user, team) and not is_team_head(kicked_out_user, team):
            user_team_membership = get_object_or_404(UserTeamMembership, user=kicked_out_user, team=team)
            user_team_membership.delete()
            send_kick_out_notification_for_kicked_user(kicked_out_user, current_user, team)

            head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                        UserTeamMembership.Status.COACH)).exclude(pk=current_user.pk)
            if head_and_coaches:
                send_kick_out_notifications_for_team_management(head_and_coaches, kicked_out_user, current_user, team)

            notifications_cache = NotificationsCountCache()
            transaction.on_commit(lambda user_id=kicked_out_user.pk: notifications_cache.increase_count_by_one(user_id))
            for team_management_user in head_and_coaches:
                transaction.on_commit(lambda user_id=team_management_user.pk: notifications_cache.increase_count_by_one(user_id))

            response = {'success': True,
                        'message': _('Игрок {kicked_out_user} исключён из команды "{team}".'
                                     .format(kicked_out_user=kicked_out_user.username, team=team.name))}
        elif is_team_management(current_user, team) and not is_team_management(kicked_out_user, team):
            user_team_membership = get_object_or_404(UserTeamMembership, user=kicked_out_user, team=team)
            user_team_membership.delete()
            send_kick_out_notification_for_kicked_user(kicked_out_user, current_user, team)

            head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                        UserTeamMembership.Status.COACH)).exclude(pk=current_user.pk)
            if head_and_coaches:
                send_kick_out_notifications_for_team_management(head_and_coaches, kicked_out_user, current_user, team)

            notifications_cache = NotificationsCountCache()
            transaction.on_commit(lambda user_id=kicked_out_user.pk: notifications_cache.increase_count_by_one(user_id))
            for team_management_user in head_and_coaches:
                transaction.on_commit(lambda user_id=team_management_user.pk: notifications_cache.increase_count_by_one(user_id))

            response = {'success': True,
                        'message': _('Игрок {kicked_out_user} исключён из команды "{team}".'
                                     .format(kicked_out_user=kicked_out_user.username, team=team.name))}
        else:
            response = {'success': False,
                        'message': _('Недостаточно прав для исключения игрока {kicked_out_user} из команды "{team}".'
                                     .format(kicked_out_user=kicked_out_user.username, team=team.name))}
        return JsonResponse(response)


class EditPlayerInfoView(TeamManagementStatusRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        edited_player_profile_slug = kwargs.get('profile_slug')
        team_slug = kwargs.get('team_slug')
        # if settings.DEBUG:
        #     sleep(1)
            # return JsonResponse({'success': True, 'form': '<p>HUI</p>'})
            # return JsonResponse({'success': False, 'message': _('Недостаточно прав для редактирования информации игрока {edited_player}.')})
        current_user = request.user
        team = get_object_or_404(Team, slug=team_slug, users=current_user, team_memb__status__in=(UserTeamMembership.Status.HEAD, UserTeamMembership.Status.COACH))
        edited_player = get_object_or_404(get_user_model(), profile__slug=edited_player_profile_slug, user_memb__team=team)
        if is_team_head(current_user, team) or (is_team_coach(current_user, team) and not is_team_management(edited_player, team)):
            edited_player_membership = edited_player.user_memb.get(team=team)
            form = EditPlayerInfoForm(instance=edited_player_membership, current_user=current_user, team=team)
            response = {'success': True,
                        'form': form.as_p()}
        else:
            response = {'success': False,
                        'message': _('Недостаточно прав для редактирования информации игрока {edited_player}.'.format(edited_player=edited_player.username))}
        return JsonResponse(response)

    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(1)
        new_head_confirmed = bool(request.POST.get('new_head_confirmed', False))
        appointed_status = request.POST.get('status')
        if appointed_status:
            try:
                appointed_status = UserTeamMembership.Status(int(request.POST.get('status')))
            except ValueError:
                return (JsonResponse({'success': False, 'message': _('Неправильно заполнена форма.')}))
        if appointed_status == UserTeamMembership.Status.HEAD and not new_head_confirmed:
            return JsonResponse({'requires_conformation': True,
                                 'message': _('Вы уверены что хотите передать управление командой? Ваш статус будет изменён на "Приглашённый игрок".')})
        edited_player_profile_slug = kwargs.get('profile_slug')
        team_slug = kwargs.get('team_slug')
        current_user = request.user
        team = get_object_or_404(Team, slug=team_slug, users=current_user, team_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                                                  UserTeamMembership.Status.COACH))
        edited_player = get_object_or_404(get_user_model(), profile__slug=edited_player_profile_slug, user_memb__team=team)
        if is_team_head(current_user, team):
            if appointed_status == UserTeamMembership.Status.HEAD:
                edited_player_team_membership = get_object_or_404(UserTeamMembership, user=edited_player, team=team)
                form = EditPlayerInfoForm(request.POST, instance=edited_player_team_membership, current_user=current_user)
                if form.is_valid():
                    form.save()
                    current_user_team_membership = get_object_or_404(UserTeamMembership, user=current_user, team=team)
                    current_user_team_membership.status = UserTeamMembership.Status.GUEST
                    current_user_team_membership.save()

                    send_new_head_notification_for_new_head(edited_player, current_user, team)

                    team_players = team.users.all().exclude(pk=current_user.pk).exclude(pk=edited_player.pk)
                    send_new_head_notification_for_players(team_players, current_user, edited_player, team)

                    notifications_cache = NotificationsCountCache()
                    transaction.on_commit(lambda user_id=edited_player.pk: notifications_cache.increase_count_by_one(user_id))
                    for team_player in team_players:
                        transaction.on_commit(lambda user_id=team_player.pk: notifications_cache.increase_count_by_one(user_id))

                    response = {'success': True,
                                'message': _('Информация об игроках {edited_player} и {current_user} обновлена.'
                                             .format(edited_player=edited_player.username, current_user=current_user.username)),
                                'new_head_slug': edited_player_profile_slug,
                                'new_head_status': UserTeamMembership.Status(int(form.data['status'])).label,
                                'new_head_number': form.data['number'],
                                'new_head_positions': form.data['positions'],
                                'last_head_slug': current_user.profile.slug,
                                'last_head_status': UserTeamMembership.Status.GUEST.label,
                                }
                else:
                    response = {'success': False,  #######################################################
                                'message': _('Неправильно заполнена форма.'),
                                'errors': form.errors}
            else:
                edited_player_team_membership = get_object_or_404(UserTeamMembership, user=edited_player, team=team)
                form = EditPlayerInfoForm(request.POST, instance=edited_player_team_membership, current_user=current_user)
                if form.is_valid():
                    form.save()
                    response = {'success': True,
                                'message': _('Информация об игроке {edited_player} сохранена.'.format(edited_player=edited_player.username)),
                                'player_slug': edited_player_profile_slug,
                                'number': form.data['number'],
                                'positions': form.data['positions']}
                    if 'status' in form.fields:
                        response['status'] = UserTeamMembership.Status(int(form.data['status'])).label
                else:
                    response = {'success': False,  #######################################################
                                'message': _('Неправильно заполнена форма.'),
                                'errors': form.errors}
        elif is_team_coach(current_user, team) and not is_team_management(edited_player, team):
            edited_player_team_membership = get_object_or_404(UserTeamMembership, user=edited_player, team=team)
            form = EditPlayerInfoForm(request.POST, instance=edited_player_team_membership, current_user=current_user)
            if form.is_valid():
                form.save()
                response = {'success': True,
                            'message': _('Информация об игроке {edited_player} обновлена.'.format(edited_player=edited_player.username)),
                            'player_slug': edited_player_profile_slug,
                            'status': UserTeamMembership.Status(int(form.data['status'])).label,
                            'number': form.data['number'],
                            'positions': form.data['positions']}
            else:
                response = {'success': False,  #######################################################
                            'message': _(f'Неправильно заполнена форма.'),
                            'errors': form.errors}
        else:
            response = {'success': False,
                        'message': _('Недостаточно прав для редактирования информации игрока {edited_player}.'.format(edited_player=edited_player.username))}
        return JsonResponse(response)


class LeaveTeamView(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        current_user = request.user
        team_slug = kwargs.get('team_slug')
        # if settings.DEBUG:
        #     sleep(2)
        #     return JsonResponse({'success': True, 'message': _('Вы покинули команду "{slug}".'.format(slug=team_slug))})
        #     return JsonResponse({'success': False, 'message': _(f'Ошибка')})
        team = get_object_or_404(Team, slug=team_slug, users=current_user)
        if not is_team_head(current_user, team):
            user_team_membership = get_object_or_404(UserTeamMembership, user=current_user, team=team)
            user_team_membership.delete()
            head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD, UserTeamMembership.Status.COACH)).exclude(pk=current_user.pk)
            send_leave_team_notifications(head_and_coaches, current_user, team)

            notifications_cache = NotificationsCountCache()
            for team_management_user in head_and_coaches:
                transaction.on_commit(lambda user_id=team_management_user.pk: notifications_cache.increase_count_by_one(user_id))

            response = {'success': True,
                        'message': _('Вы покинули команду "{team}".'.format(team=team.name))}
        else:
            response = {'success': False,
                        'message': _('Вы глава команды "{team}". Перед тем как выйти из команды, передайте руководство другому члену команды.'.format(team=team.name))}
        return JsonResponse(response)
