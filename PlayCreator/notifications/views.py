import json
from itertools import chain
from time import sleep

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.db.models import Value
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.utils.translation import gettext as _
from django.views import View
from django.db import transaction

from Config import settings
from general_resources.services import validate_id_type_from_ajax, validate_id_in_database
from interaction_with_team.services import accept_invitation, decline_invitation, accept_request_to_join,\
    decline_request_to_join
from .models import InviteNotification, InvitationAcceptedNotification, InvitationDeclinedNotification, \
    RequestNotification, RequestAcceptedNotificationForReviewers, RequestAcceptedNotificationForRequester, \
    RequestDeclinedNotificationForReviewers, RequestDeclinedNotificationForRequester, \
    KickOutNotificationForKickedUser, KickOutNotificationForTeamManagement, LeaveTeamNotification, \
    NewHeadNotificationForPlayers, NewHeadNotificationForNewHead, TeamDisbandedNotification, \
    AccountDeletedAndKickedFromTeam
from .services import NotificationsCountCache, \
    send_invitation_accepted_notifications, send_invitation_declined_notification, \
    send_request_accepted_notifications_for_reviewers, send_request_accepted_notification_for_requester, \
    send_request_declined_notification_for_reviewers, send_request_declined_notification_for_requester
from interaction_with_team.mixins import TeamManagementStatusRequiredMixin
from teams.models import UserTeamMembership


class LoadNotificationsListView(LoginRequiredMixin, View):
    def get(self, request):
        # if settings.DEBUG:
        #     sleep(3)
        user = request.user
        invite_notifications = user.inv_notifications_recipient.filter(reviewed=False). \
            select_related('recipient__profile'). \
            select_related('invitation__inviter'). \
            select_related('invitation__inviter__profile'). \
            select_related('invitation__team'). \
            only('created_at', 'recipient__profile__slug', 'invitation__is_accepted',
                 'invitation__inviter__username', 'invitation__inviter__profile__slug',
                 'invitation__team__name', 'invitation__team__slug'). \
            annotate(model_type=Value('invite_notification'))
        invitation_accepted_notifications = user.inv_acc_notifications_recipient.filter(viewed=False). \
            select_related('invitation__invitee'). \
            select_related('invitation__invitee__profile'). \
            select_related('invitation__inviter'). \
            select_related('invitation__inviter__profile'). \
            select_related('invitation__team'). \
            only('created_at', 'recipient__id',
                 'invitation__invitee__username', 'invitation__invitee__profile__slug',
                 'invitation__inviter__username', 'invitation__inviter__profile__slug',
                 'invitation__team__name', 'invitation__team__slug'). \
            annotate(model_type=Value('invitation_accepted_notification'))
        invitation_declined_notifications = user.inv_dec_notifications_recipient.filter(viewed=False). \
            select_related('invitation__invitee'). \
            select_related('invitation__invitee__profile'). \
            select_related('invitation__team'). \
            only('created_at', 'recipient__id',
                 'invitation__invitee__username', 'invitation__invitee__profile__slug',
                 'invitation__team__name', 'invitation__team__slug'). \
            annotate(model_type=Value('invitation_declined_notification'))

        request_notifications = user.req_notifications_rec.filter(reviewed=False). \
            select_related('request_to_join__requester'). \
            select_related('request_to_join__requester__profile'). \
            select_related('request_to_join__team'). \
            only('created_at', 'request_to_join__is_accepted',
                 'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
                 'request_to_join__team__name', 'request_to_join__team__slug', ). \
            annotate(model_type=Value('request_notification'))
        request_accepted_notifications_for_reviewers = user.req_acc_notifications_for_reviewers_recipient.filter(
            viewed=False). \
            select_related('request_to_join__requester'). \
            select_related('request_to_join__requester__profile'). \
            select_related('request_to_join__team'). \
            select_related('request_to_join__who_reviewed'). \
            select_related('request_to_join__who_reviewed__profile'). \
            only('created_at', 'recipient__id',
                 'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
                 'request_to_join__team__name', 'request_to_join__team__slug',
                 'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
            annotate(model_type=Value('request_accepted_notification_for_reviewers'))
        request_accepted_notifications_for_requester = user.req_acc_notifications_for_requester_recipient.filter(
            viewed=False). \
            select_related('request_to_join__team'). \
            select_related('request_to_join__who_reviewed'). \
            select_related('request_to_join__who_reviewed__profile'). \
            only('created_at', 'recipient__id', 'request_to_join__team__name', 'request_to_join__team__slug',
                 'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
            annotate(model_type=Value('request_accepted_notification_for_requester'))
        request_declined_notifications_for_reviewers = user.req_dec_notifications_for_reviewers_recipient.filter(
            viewed=False). \
            select_related('request_to_join__requester'). \
            select_related('request_to_join__requester__profile'). \
            select_related('request_to_join__team'). \
            select_related('request_to_join__who_reviewed'). \
            select_related('request_to_join__who_reviewed__profile'). \
            only('created_at', 'recipient__id',
                 'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
                 'request_to_join__team__name', 'request_to_join__team__slug',
                 'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
            annotate(model_type=Value('request_declined_notification_for_reviewers'))
        request_declined_notifications_for_requester = user.req_dec_notifications_for_requester_recipient.filter(
            viewed=False). \
            select_related('request_to_join__team'). \
            select_related('request_to_join__who_reviewed'). \
            select_related('request_to_join__who_reviewed__profile'). \
            only('created_at', 'recipient__id', 'request_to_join__team__name', 'request_to_join__team__slug',
                 'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
            annotate(model_type=Value('request_declined_notification_for_requester'))

        kick_out_notifications_for_kicked_user = user.kick_out_notification_for_kicked_user_recipient.filter(
            viewed=False). \
            select_related('who_kicked_out'). \
            select_related('who_kicked_out__profile'). \
            select_related('team'). \
            only('created_at', 'recipient__id', 'who_kicked_out__username', 'who_kicked_out__profile__slug',
                 'team__name', 'team__slug'). \
            annotate(model_type=Value('kick_out_notification_for_kicked_user'))
        kick_out_notifications_for_team_management = user.kick_out_notification_for_management_recipient.filter(
            viewed=False). \
            select_related('kicked_player'). \
            select_related('kicked_player__profile'). \
            select_related('who_kicked_out'). \
            select_related('who_kicked_out__profile'). \
            select_related('team'). \
            only('created_at', 'recipient_id', 'kicked_player__username', 'kicked_player__profile__slug',
                 'who_kicked_out__username', 'who_kicked_out__profile__slug', 'team__name', 'team__slug'). \
            annotate(model_type=Value('kick_out_notification_for_team_management'))

        leave_team_notifications = user.leave_notification_recipient.filter(viewed=False). \
            select_related('who_leave'). \
            select_related('who_leave__profile'). \
            select_related('team'). \
            only('created_at', 'recipient_id', 'who_leave__username', 'who_leave__profile__slug', 'team__name',
                 'team__slug'). \
            annotate(model_type=Value('leave_team_notification'))

        new_head_notifications_for_players = user.new_head_notification_for_players_recipient.filter(viewed=False). \
            select_related('last_head'). \
            select_related('last_head__profile'). \
            select_related('new_head'). \
            select_related('new_head__profile'). \
            select_related('team'). \
            only('created_at', 'recipient__id', 'last_head__username', 'last_head__profile__slug',
                 'new_head__username', 'new_head__profile__slug', 'team__name', 'team__slug'). \
            annotate(model_type=Value('new_head_notification_for_players'))
        new_head_notifications_for_new_head = user.new_head_notification_for_new_head_recipient.filter(viewed=False). \
            select_related('last_head'). \
            select_related('last_head__profile'). \
            select_related('team'). \
            only('created_at', 'recipient__id', 'last_head__username', 'last_head__profile__slug', 'team__name',
                 'team__slug'). \
            annotate(model_type=Value('new_head_notification_for_new_head'))

        team_disbanded_notifications = user.team_disbanded_notification_recipient.filter(viewed=False). \
            select_related('who_disbanded'). \
            select_related('who_disbanded__profile'). \
            only('created_at', 'recipient__id', 'who_disbanded__username', 'who_disbanded__profile__slug', 'team_name'). \
            annotate(model_type=Value('team_disbanded_notification'))

        player_delete_account_and_kicked_notifications = user.account_deleted_and_kicked_notification_recipient.filter(viewed=False). \
            select_related('who_delete'). \
            select_related('who_delete__profile'). \
            select_related('team'). \
            only('created_at', 'recipient__id', 'who_delete__username', 'who_delete__profile__slug', 'team__name',
                 'team__slug'). \
            annotate(model_type=Value('player_delete_account_and_kicked_notification'))

        notifications = sorted(
            chain(invite_notifications,
                  invitation_accepted_notifications, invitation_declined_notifications,
                  request_notifications,
                  request_accepted_notifications_for_reviewers, request_accepted_notifications_for_requester,
                  request_declined_notifications_for_reviewers, request_declined_notifications_for_requester,
                  kick_out_notifications_for_kicked_user, kick_out_notifications_for_team_management,
                  leave_team_notifications,
                  new_head_notifications_for_players, new_head_notifications_for_new_head,
                  team_disbanded_notifications,
                  player_delete_account_and_kicked_notifications),
            key=lambda x: x.created_at
        )
        html = render_to_string('notifications/notifications_list.html', {'notifications': notifications})
        return JsonResponse({'notifications_html': html})


class AcceptInvitationView(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        request_data = json.loads(request.body)
        invite_notification_id = request_data.get('notification-id', None)
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': 'Приглашение принято'})
        #     return JsonResponse({'success': False, 'message': 'Ошибка'})
        if validate_id_type_from_ajax(invite_notification_id):
            current_user = request.user
            invite_notification = get_object_or_404(InviteNotification, pk=invite_notification_id,
                                                    recipient=current_user, reviewed=False, invitation__is_accepted=None)
            invitation = invite_notification.invitation
            team = invitation.team
            incoming_user = invitation.invitee
            response = accept_invitation(invitation, team, incoming_user)
            if response['success']:
                head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                            UserTeamMembership.Status.COACH))
                send_invitation_accepted_notifications(head_and_coaches, invitation)
                invite_notification.reviewed = True
                invite_notification.save()

                notifications_cache = NotificationsCountCache()
                transaction.on_commit(lambda user_id=current_user.pk: notifications_cache.decrease_count_by_one(user_id))

                for team_management_user in head_and_coaches:
                    transaction.on_commit(lambda user_id=team_management_user.pk: notifications_cache.increase_count_by_one(user_id))
            # print(1/0)
        else:
            response = {'success': False,
                        'message': _('Ошибка запроса. Неверные данные.')}
        return JsonResponse(response)


class DeclineInvitationView(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        request_data = json.loads(request.body)
        invite_notification_id = request_data.get('notification-id', None)
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': 'Приглашение отклонено'})
        #     return JsonResponse({'success': False, 'message': 'Ошибка'})
        if validate_id_type_from_ajax(invite_notification_id):
            current_user = request.user
            invite_notification = get_object_or_404(InviteNotification, pk=invite_notification_id,
                                                    recipient=current_user, reviewed=False, invitation__is_accepted=None)
            invitation = invite_notification.invitation
            inviter = invitation.inviter
            response = decline_invitation(invitation)
            if response['success']:
                send_invitation_declined_notification(inviter, invitation)
                invite_notification.reviewed = True
                invite_notification.save()

                notifications_cache = NotificationsCountCache()
                transaction.on_commit(lambda user_id=current_user.pk: notifications_cache.decrease_count_by_one(user_id))
                transaction.on_commit(lambda user_id=inviter.pk: notifications_cache.increase_count_by_one(user_id))
            # print(1/0)
        else:
            response = {'success': False,
                        'message': _('Ошибка запроса. Неверные данные.')}
        return JsonResponse(response)


class AcceptJoinRequestView(TeamManagementStatusRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        request_data = json.loads(request.body)
        request_notification_id = request_data.get('notification-id', None)
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': 'Запрос одобрен'})
        #     return JsonResponse({'success': False, 'message': 'Ошибка'})
        if validate_id_type_from_ajax(request_notification_id):
            current_user = request.user
            request_notification = get_object_or_404(RequestNotification, pk=request_notification_id,
                                                     recipients=current_user, reviewed=False,
                                                     request_to_join__is_accepted=None,
                                                     request_to_join__who_reviewed=None)
            request_to_join = request_notification.request_to_join
            team = request_to_join.team
            incoming_user = request_to_join.requester
            response, who_reviewed_pk = accept_request_to_join(current_user, request_to_join, team, incoming_user)
            if response['success']:
                head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                            UserTeamMembership.Status.COACH)).exclude(pk=who_reviewed_pk)
                send_request_accepted_notifications_for_reviewers(head_and_coaches, request_to_join)
                send_request_accepted_notification_for_requester(incoming_user, request_to_join)
                request_notification.reviewed = True
                request_notification.save()

                notifications_cache = NotificationsCountCache()
                transaction.on_commit(lambda user_id=current_user.pk: notifications_cache.decrease_count_by_one(user_id))
                # Для правления команды не нужно увеличивать или уменьшать счётчик уведомлений в кеше,
                # потому что уведомление и заявка в команду одна для всего правления. Если её кто-то одобрит
                # из правления команды, заявка пропадёт у всех членов правления команды из списка уведомлений (-1 в счётчике уведомлений),
                # но при этом им будет отправлено уведомление что заявку игрока одобрил другой член правления (+1 в счётчике уведомлений).
                transaction.on_commit(lambda user_id=incoming_user.pk: notifications_cache.increase_count_by_one(user_id))
            # print(1/0)
        else:
            response = {'success': False,
                        'message': _('Ошибка запроса. Неверные данные.')}
        return JsonResponse(response)


class DeclineJoinRequestView(TeamManagementStatusRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        request_data = json.loads(request.body)
        request_notification_id = request_data.get('notification-id', None)
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': 'Запрос отклонён'})
        #     return JsonResponse({'success': False, 'message': 'Ошибка'})
        if validate_id_type_from_ajax(request_notification_id):
            current_user = request.user
            request_notification = get_object_or_404(RequestNotification, pk=request_notification_id,
                                                     recipients=current_user, reviewed=False,
                                                     request_to_join__is_accepted=None,
                                                     request_to_join__who_reviewed=None)
            request_to_join = request_notification.request_to_join
            team = request_to_join.team
            requester = request_to_join.requester
            response, who_reviewed_pk = decline_request_to_join(current_user, request_to_join, team, requester)
            if response['success']:
                head_and_coaches = team.users.filter(user_memb__status__in=(UserTeamMembership.Status.HEAD,
                                                                            UserTeamMembership.Status.COACH)).exclude(pk=who_reviewed_pk)
                send_request_declined_notification_for_reviewers(head_and_coaches, request_to_join)
                send_request_declined_notification_for_requester(requester, request_to_join)
                request_notification.reviewed = True
                request_notification.save()

                notifications_cache = NotificationsCountCache()
                transaction.on_commit(lambda user_id=current_user.pk: notifications_cache.decrease_count_by_one(user_id))
                # Для правления команды не нужно увеличивать или уменьшать счётчик уведомлений в кеше,
                # потому что уведомление и заявка в команду одна для всего правления. Если её кто-то отклонит
                # из правления команды, заявка пропадёт у всех членов правления команды из списка уведомлений (-1 в счётчике уведомлений),
                # но при этом им будет отправлено уведомление что заявку игрока отклонил другой член правления (+1 в счётчике уведомлений).
                transaction.on_commit(lambda user_id=requester.pk: notifications_cache.increase_count_by_one(user_id))
            # print(1/0)
        else:
            response = {'success': False,
                        'message': _('Ошибка запроса. Неверные данные.')}
        return JsonResponse(response)


class ReviewInfoNotification(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        request_data = json.loads(request.body)
        notification_id = request_data.get('notification-id', None)
        # notification_id = kwargs.get('notification_id', None)
        notification_type = request_data.get('notification-type', None)
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': 'Уведомление рассмотрено'})
        #     return JsonResponse({'success': False, 'message': 'Ошибка'})
        if validate_id_type_from_ajax(notification_id) and notification_type:
            match notification_type:
                case 'invitation_accepted_notification':
                    model_type = InvitationAcceptedNotification
                case 'invitation_declined_notification':
                    model_type = InvitationDeclinedNotification
                case 'request_accepted_notification_for_reviewers':
                    model_type = RequestAcceptedNotificationForReviewers
                case 'request_accepted_notification_for_requester':
                    model_type = RequestAcceptedNotificationForRequester
                case 'request_declined_notification_for_reviewers':
                    model_type = RequestDeclinedNotificationForReviewers
                case 'request_declined_notification_for_requester':
                    model_type = RequestDeclinedNotificationForRequester
                case 'kick_out_notification_for_kicked_user':
                    model_type = KickOutNotificationForKickedUser
                case 'kick_out_notification_for_team_management':
                    model_type = KickOutNotificationForTeamManagement
                case 'leave_team_notification':
                    model_type = LeaveTeamNotification
                case 'new_head_notification_for_players':
                    model_type = NewHeadNotificationForPlayers
                case 'new_head_notification_for_new_head':
                    model_type = NewHeadNotificationForNewHead
                case 'team_disbanded_notification':
                    model_type = TeamDisbandedNotification
                case 'player_delete_account_and_kicked_notification':
                    model_type = AccountDeletedAndKickedFromTeam
                case _:
                    response = {'success': False,
                                'message': 'Ошибка запроса. Неверные данные.'}
                    return JsonResponse(response)
            current_user = request.user
            notification = get_object_or_404(model_type, pk=notification_id, recipient=current_user)
            notification.viewed = True
            notification.save()
            notifications_cache = NotificationsCountCache()
            transaction.on_commit(lambda: notifications_cache.decrease_count_by_one(current_user.pk))
            response = {'success': True,
                        'message': f'Уведомление просмотренно.'}
            # print(1 / 0)
        else:
            response = {'success': False,
                        'message': 'Ошибка запроса. Неверные данные.'}
        return JsonResponse(response)