from typing import Union

from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.core.cache import cache
from django.db.models import Q, Count

from interaction_with_team.models import Invitation, RequestToJoin
from .models import InviteNotification, InvitationAcceptedNotification, InvitationDeclinedNotification, \
    RequestNotification, RequestAcceptedNotificationForReviewers, RequestAcceptedNotificationForRequester, \
    RequestDeclinedNotificationForReviewers, RequestDeclinedNotificationForRequester, TeamDisbandedNotification, \
    KickOutNotificationForKickedUser, KickOutNotificationForTeamManagement, LeaveTeamNotification, \
    NewHeadNotificationForPlayers, NewHeadNotificationForNewHead, AccountDeletedAndKickedFromTeam
from teams.models import Team


# def review_notification(model, notification_pk: int | str, recipient: get_user_model()):
#     notification = get_object_or_404(model, pk=notification_pk, recipient=recipient)
#     notification.reviewed = True
#     # notification.save()
#     return notification


class NotificationsCountCache:
    cache = cache
    notifications_count_cache_key: str = f'notifications_count_user:'

    def user_has_cached_notifications_count(self, user_id: str | int) -> bool:
        return self.cache.has_key(self.notifications_count_cache_key + str(user_id))

    def set_notifications_count(self, user_id: str | int, notifications_count: int, timeout: int = 120) -> None:
        self.cache.set(self.notifications_count_cache_key + str(user_id), notifications_count, timeout=timeout)

    def get_notifications_count(self, user_id: str | int) -> int | None:
        return self.cache.get(self.notifications_count_cache_key + str(user_id))

    def decrease_count_by_one(self, user_id: str | int) -> int | None:
        try:
            final_value = self.cache.decr(self.notifications_count_cache_key + str(user_id), 1)
            return final_value
        except ValueError:
            return None

    def increase_count_by_one(self, user_id: str | int) -> int | None:
        try:
            final_value = self.cache.incr(self.notifications_count_cache_key + str(user_id), 1)
            return final_value
        except ValueError:
            return None


def send_invitation_accepted_notifications(team_management_users: list, invitation: 'Invitation') -> None:
    invitation_accepted_notifications = [
        InvitationAcceptedNotification(recipient=team_management_user, invitation=invitation)
        for team_management_user in team_management_users
    ]
    InvitationAcceptedNotification.objects.bulk_create(invitation_accepted_notifications)


def send_invitation_declined_notification(inviter: get_user_model(), invitation: 'Invitation') -> None:
    InvitationDeclinedNotification.objects.create(recipient=inviter, invitation=invitation)


def send_request_accepted_notifications_for_reviewers(team_management_users: list, request_to_join: 'RequestToJoin') -> None:
    request_accepted_notifications_for_reviewers = [
        RequestAcceptedNotificationForReviewers(recipient=team_management_user, request_to_join=request_to_join)
        for team_management_user in team_management_users
    ]
    RequestAcceptedNotificationForReviewers.objects.bulk_create(request_accepted_notifications_for_reviewers)


def send_request_accepted_notification_for_requester(requester: get_user_model(), request_to_join: 'RequestToJoin') -> None:
    RequestAcceptedNotificationForRequester.objects.create(recipient=requester, request_to_join=request_to_join)


def send_request_declined_notification_for_reviewers(team_management_users: list, request_to_join: 'RequestToJoin') -> None:
    request_declined_notifications_for_reviewers = [
        RequestDeclinedNotificationForReviewers(recipient=team_management_user, request_to_join=request_to_join)
        for team_management_user in team_management_users
    ]
    RequestDeclinedNotificationForReviewers.objects.bulk_create(request_declined_notifications_for_reviewers)


def send_request_declined_notification_for_requester(requester: get_user_model(), request_to_join: 'RequestToJoin') -> None:
    RequestDeclinedNotificationForRequester.objects.create(recipient=requester, request_to_join=request_to_join)


def send_kick_out_notification_for_kicked_user(kicked_out_user: get_user_model(), who_kicked_out: get_user_model(), team: 'Team') -> None:
    KickOutNotificationForKickedUser.objects.create(recipient=kicked_out_user, who_kicked_out=who_kicked_out, team=team)


def send_kick_out_notifications_for_team_management(team_management_users: list, kicked_player: get_user_model(),
                                                    who_kicked_out: get_user_model(), team: 'Team') -> None:
    kick_out_notifications_for_team_management = [
        KickOutNotificationForTeamManagement(recipient=team_management_user, kicked_player=kicked_player,
                                             who_kicked_out=who_kicked_out, team=team)
        for team_management_user in team_management_users
    ]
    KickOutNotificationForTeamManagement.objects.bulk_create(kick_out_notifications_for_team_management)


def send_leave_team_notifications(team_management_users: list, who_leave: get_user_model(), team: 'Team') -> None:
    leave_team_notifications = [
        LeaveTeamNotification(recipient=team_management_user, who_leave=who_leave, team=team)
        for team_management_user in team_management_users
    ]
    LeaveTeamNotification.objects.bulk_create(leave_team_notifications)


def send_new_head_notification_for_players(team_players: list, last_head: get_user_model(),
                                           new_head: get_user_model(), team: 'Team') -> None:
    new_head_notifications_for_players = [
        NewHeadNotificationForPlayers(recipient=player, last_head=last_head, new_head=new_head, team=team) for
        player in team_players]
    NewHeadNotificationForPlayers.objects.bulk_create(new_head_notifications_for_players)


def send_new_head_notification_for_new_head(new_head: get_user_model(), last_head: get_user_model(), team: 'Team') -> None:
    NewHeadNotificationForNewHead.objects.create(recipient=new_head, last_head=last_head, team=team)


def send_team_disbanded_notifications(team_players: list, who_disbanded: get_user_model(), team_name: str) -> None:
    team_disbanded_notifications = [
        TeamDisbandedNotification(recipient=team_player, who_disbanded=who_disbanded, team_name=team_name)
        for team_player in team_players
    ]
    TeamDisbandedNotification.objects.bulk_create(team_disbanded_notifications)


# def send_player_delete_account_and_kicked_notification(team_management_users: list, who_delete: get_user_model(), team: 'Team') -> None:
#     player_delete_account_and_kicked_notifications = [
#         AccountDeletedAndKickedFromTeam(recipient=team_player, who_delete=who_delete, team=team)
#         for team_player in team_management_users
#     ]
#     AccountDeletedAndKickedFromTeam.objects.bulk_create(player_delete_account_and_kicked_notifications)


def send_player_delete_account_and_kicked_notification(teams_with_management: list, who_delete: get_user_model()) -> None:
    player_delete_account_and_kicked_notifications = []
    for team in teams_with_management:
        for user in team.management:
            player_delete_account_and_kicked_notifications\
                .append(AccountDeletedAndKickedFromTeam(recipient=user, who_delete=who_delete, team=team))
    AccountDeletedAndKickedFromTeam.objects.bulk_create(player_delete_account_and_kicked_notifications)


def delete_all_notifications_for_user(user: get_user_model()):
    Invitation.objects.filter(is_accepted=None).filter(Q(inviter=user) | Q(invitee=user)).delete()
    RequestToJoin.objects.filter(is_accepted=None)\
        .filter(Q(requester=user) | Q(reviewers=user))\
        .annotate(num_reviewers=Count('reviewers'))\
        .filter(Q(requester=user) | Q(num_reviewers=1))\
        .delete()
    InvitationAcceptedNotification.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    InvitationDeclinedNotification.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    RequestAcceptedNotificationForReviewers.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    RequestAcceptedNotificationForRequester.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    RequestDeclinedNotificationForReviewers.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    RequestDeclinedNotificationForRequester.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    KickOutNotificationForKickedUser.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    KickOutNotificationForTeamManagement.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    LeaveTeamNotification.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    NewHeadNotificationForPlayers.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    NewHeadNotificationForNewHead.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    TeamDisbandedNotification.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()
    AccountDeletedAndKickedFromTeam.objects.filter(Q(viewed=False) & Q(recipient=user)).delete()