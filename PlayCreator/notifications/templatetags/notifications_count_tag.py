from itertools import chain
from django import template
from django.db.models import Value, F
from django.core.cache import cache

from interaction_with_team.models import Invitation, RequestToJoin
from ..services import NotificationsCountCache

register = template.Library()


@register.simple_tag(takes_context=True)
def get_notifications_count(context):
    current_user = context['request'].user
    current_user_pk = current_user.pk

    notifications_cache = NotificationsCountCache()
    notifications_count = notifications_cache.get_notifications_count(current_user_pk)

    if not notifications_count:
        invite_notifications_number = current_user.inv_notifications_recipient.filter(reviewed=False).count()
        invitation_accepted_notifications_number = current_user.inv_acc_notifications_recipient.filter(viewed=False).count()
        invitation_declined_notifications_number = current_user.inv_dec_notifications_recipient.filter(viewed=False).count()

        request_notifications_number = current_user.req_notifications_rec.filter(reviewed=False).count()
        request_accepted_notifications_for_reviewers_number = current_user.req_acc_notifications_for_reviewers_recipient.filter(viewed=False).count()
        request_accepted_notifications_for_requester_number = current_user.req_acc_notifications_for_requester_recipient.filter(viewed=False).count()
        request_declined_notifications_for_reviewers_number = current_user.req_dec_notifications_for_reviewers_recipient.filter(viewed=False).count()
        request_declined_notifications_for_requester_number = current_user.req_dec_notifications_for_requester_recipient.filter(viewed=False).count()

        kick_out_notifications_for_kicked_user_number = current_user.kick_out_notification_for_kicked_user_recipient.filter(viewed=False).count()
        kick_out_notifications_for_team_management_number = current_user.kick_out_notification_for_management_recipient.filter(viewed=False).count()

        leave_team_notifications_number = current_user.leave_notification_recipient.filter(viewed=False).count()

        new_head_notifications_for_players_number = current_user.new_head_notification_for_players_recipient.filter(viewed=False).count()
        new_head_notifications_for_new_head_number = current_user.new_head_notification_for_new_head_recipient.filter(viewed=False).count()

        team_disbanded_notifications_number = current_user.team_disbanded_notification_recipient.filter(viewed=False).count()

        notifications_count = invite_notifications_number + \
                              invitation_accepted_notifications_number + invitation_declined_notifications_number + \
                              request_notifications_number + \
                              request_accepted_notifications_for_reviewers_number + request_accepted_notifications_for_requester_number + \
                              request_declined_notifications_for_reviewers_number + request_declined_notifications_for_requester_number + \
                              kick_out_notifications_for_kicked_user_number + kick_out_notifications_for_team_management_number + \
                              leave_team_notifications_number + \
                              new_head_notifications_for_players_number + new_head_notifications_for_new_head_number + \
                              team_disbanded_notifications_number

        notifications_cache.set_notifications_count(current_user_pk, notifications_count)

    return notifications_count


# @register.inclusion_tag('notifications/notifications_drop_menu.html', takes_context=True)
# def show_notifications_drop_menu(context):
#     user = context['request'].user
#     invite_notifications = user.inv_notifications_recipient.filter(reviewed=False). \
#         select_related('recipient__profile'). \
#         select_related('invitation__inviter'). \
#         select_related('invitation__inviter__profile'). \
#         select_related('invitation__team'). \
#         only('created_at', 'recipient__profile__slug', 'invitation__is_accepted',
#              'invitation__inviter__username', 'invitation__inviter__profile__slug',
#              'invitation__team__name', 'invitation__team__slug'). \
#         annotate(model_type=Value('invite_notification'))
#     invitation_accepted_notifications = user.inv_acc_notifications_recipient.filter(viewed=False). \
#         select_related('invitation__invitee'). \
#         select_related('invitation__invitee__profile'). \
#         select_related('invitation__inviter'). \
#         select_related('invitation__inviter__profile'). \
#         select_related('invitation__team'). \
#         only('created_at', 'recipient__id',
#              'invitation__invitee__username', 'invitation__invitee__profile__slug',
#              'invitation__inviter__username', 'invitation__inviter__profile__slug',
#              'invitation__team__name', 'invitation__team__slug'). \
#         annotate(model_type=Value('invitation_accepted_notification'))
#     invitation_declined_notifications = user.inv_dec_notifications_recipient.filter(viewed=False). \
#         select_related('invitation__invitee'). \
#         select_related('invitation__invitee__profile'). \
#         select_related('invitation__team'). \
#         only('created_at', 'recipient__id',
#              'invitation__invitee__username', 'invitation__invitee__profile__slug',
#              'invitation__team__name', 'invitation__team__slug'). \
#         annotate(model_type=Value('invitation_declined_notification'))
#
#     request_notifications = user.req_notifications_rec.filter(reviewed=False). \
#         select_related('request_to_join__requester'). \
#         select_related('request_to_join__requester__profile'). \
#         select_related('request_to_join__team'). \
#         only('created_at', 'request_to_join__is_accepted',
#              'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
#              'request_to_join__team__name', 'request_to_join__team__slug',). \
#         annotate(model_type=Value('request_notification'))
#     request_accepted_notifications_for_reviewers = user.req_acc_notifications_for_reviewers_recipient.filter(viewed=False). \
#         select_related('request_to_join__requester'). \
#         select_related('request_to_join__requester__profile'). \
#         select_related('request_to_join__team'). \
#         select_related('request_to_join__who_reviewed'). \
#         select_related('request_to_join__who_reviewed__profile'). \
#         only('created_at', 'recipient__id',
#              'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
#              'request_to_join__team__name', 'request_to_join__team__slug',
#              'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
#         annotate(model_type=Value('request_accepted_notification_for_reviewers'))
#     request_accepted_notifications_for_requester = user.req_acc_notifications_for_requester_recipient.filter(viewed=False). \
#         select_related('request_to_join__team'). \
#         select_related('request_to_join__who_reviewed'). \
#         select_related('request_to_join__who_reviewed__profile'). \
#         only('created_at', 'recipient__id', 'request_to_join__team__name', 'request_to_join__team__slug',
#              'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
#         annotate(model_type=Value('request_accepted_notification_for_requester'))
#     request_declined_notifications_for_reviewers = user.req_dec_notifications_for_reviewers_recipient.filter(viewed=False). \
#         select_related('request_to_join__requester'). \
#         select_related('request_to_join__requester__profile'). \
#         select_related('request_to_join__team'). \
#         select_related('request_to_join__who_reviewed'). \
#         select_related('request_to_join__who_reviewed__profile'). \
#         only('created_at', 'recipient__id',
#              'request_to_join__requester__username', 'request_to_join__requester__profile__slug',
#              'request_to_join__team__name', 'request_to_join__team__slug',
#              'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
#         annotate(model_type=Value('request_declined_notification_for_reviewers'))
#     request_declined_notifications_for_requester = user.req_dec_notifications_for_requester_recipient.filter(viewed=False). \
#         select_related('request_to_join__team'). \
#         select_related('request_to_join__who_reviewed'). \
#         select_related('request_to_join__who_reviewed__profile'). \
#         only('created_at', 'recipient__id', 'request_to_join__team__name', 'request_to_join__team__slug',
#              'request_to_join__who_reviewed__username', 'request_to_join__who_reviewed__profile__slug'). \
#         annotate(model_type=Value('request_declined_notification_for_requester'))
#
#     kick_out_notifications_for_kicked_user = user.kick_out_notification_for_kicked_user_recipient.filter(viewed=False).\
#         select_related('who_kicked_out'). \
#         select_related('who_kicked_out__profile'). \
#         select_related('team').\
#         only('created_at', 'recipient__id', 'who_kicked_out__username', 'who_kicked_out__profile__slug', 'team__name', 'team__slug').\
#         annotate(model_type=Value('kick_out_notification_for_kicked_user'))
#     kick_out_notifications_for_team_management = user.kick_out_notification_for_management_recipient.filter(viewed=False).\
#         select_related('kicked_player').\
#         select_related('kicked_player__profile').\
#         select_related('who_kicked_out').\
#         select_related('who_kicked_out__profile').\
#         select_related('team').\
#         only('created_at', 'recipient_id', 'kicked_player__username', 'kicked_player__profile__slug',
#              'who_kicked_out__username', 'who_kicked_out__profile__slug', 'team__name', 'team__slug').\
#         annotate(model_type=Value('kick_out_notification_for_team_management'))
#
#     leave_team_notifications = user.leave_notification_recipient.filter(viewed=False).\
#         select_related('who_leave').\
#         select_related('who_leave__profile').\
#         select_related('team').\
#         only('created_at', 'recipient_id', 'who_leave__username', 'who_leave__profile__slug', 'team__name', 'team__slug').\
#         annotate(model_type=Value('leave_team_notification'))
#
#     new_head_notifications_for_players = user.new_head_notification_for_players_recipient.filter(viewed=False).\
#         select_related('last_head').\
#         select_related('last_head__profile').\
#         select_related('new_head').\
#         select_related('new_head__profile').\
#         select_related('team').\
#         only('created_at', 'recipient__id', 'last_head__username', 'last_head__profile__slug',
#              'new_head__username', 'new_head__profile__slug', 'team__name', 'team__slug').\
#         annotate(model_type=Value('new_head_notification_for_players'))
#     new_head_notifications_for_new_head = user.new_head_notification_for_new_head_recipient.filter(viewed=False).\
#         select_related('last_head').\
#         select_related('last_head__profile').\
#         select_related('team').\
#         only('created_at', 'recipient__id', 'last_head__username', 'last_head__profile__slug', 'team__name', 'team__slug').\
#         annotate(model_type=Value('new_head_notification_for_new_head'))
#
#     team_disbanded_notifications = user.team_disbanded_notification_recipient.filter(viewed=False).\
#         select_related('who_disbanded').\
#         select_related('who_disbanded__profile').\
#         only('created_at', 'recipient__id', 'who_disbanded__username', 'who_disbanded__profile__slug', 'team_name').\
#         annotate(model_type=Value('team_disbanded_notification'))
#
#     notifications = sorted(
#         chain(invite_notifications,
#               invitation_accepted_notifications, invitation_declined_notifications,
#               request_notifications,
#               request_accepted_notifications_for_reviewers, request_accepted_notifications_for_requester,
#               request_declined_notifications_for_reviewers, request_declined_notifications_for_requester,
#               kick_out_notifications_for_kicked_user, kick_out_notifications_for_team_management,
#               leave_team_notifications,
#               new_head_notifications_for_players, new_head_notifications_for_new_head,
#               team_disbanded_notifications),
#         key=lambda x: x.created_at
#     )
#
#     return {'notifications': notifications}
#     # return {'notifications': invite_notifications}
#     # return {'notifications': request_notifications}