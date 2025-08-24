from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext as _

from teams.models import Team, UserTeamMembership
from .models import Invitation, RequestToJoin
from notifications.models import InviteNotification, RequestNotification


def is_team_head(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет является ли пользователь (user) главой команды (team)'''
    return user.user_memb.filter(team=team, status=UserTeamMembership.Status.HEAD).exists()


def is_team_coach(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет является ли пользователь (user) тренером команды (team)'''
    return user.user_memb.filter(team=team, status=UserTeamMembership.Status.COACH).exists()


def is_team_management(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет является ли пользователь (user) одним из руководителей команды (team)'''
    return user.user_memb.filter(team=team, status__in=(UserTeamMembership.Status.HEAD,
                                                        UserTeamMembership.Status.COACH)).exists()


def is_team_regular_player(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет является ли пользователь (user) постоянным игроком команды (team). Приглащённые игроки не учитываются'''
    return user.user_memb.filter(team=team, status__in=(UserTeamMembership.Status.HEAD,
                                                        UserTeamMembership.Status.COACH,
                                                        UserTeamMembership.Status.PLAYER)).exists()


def is_user_in_team(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет состоит ли пользователь (user) в команде (team)'''
    return user.user_memb.filter(team=team).exists()


def is_user_have_actual_invitation_in_team(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет есть ли для пользователя (user) не рассмотренные приглашения в команду (team)'''
    return user.invitations_invitee.filter(is_accepted=None, team=team).exists()


def is_user_have_actual_request_to_team(user: 'get_user_model()', team: 'Team') -> bool:
    '''Функция проверяет есть ли не рассмотренные руководством команды (team) запросы на присоединение к команде для пользователя (user)'''
    return user.requests_requester.filter(is_accepted=None, team=team).exists()


def accept_invitation(invitation: 'Invitation', team: 'Team', incoming_user: 'get_user_model()') -> dict:
    if not is_user_in_team(incoming_user, team):
        invitation.is_accepted = True
        invitation.save()
        UserTeamMembership.objects.create(user=incoming_user, team=team, status=UserTeamMembership.Status.GUEST)
        response = {'success': True,
                    'message': _('Приглашение в команду "{team}" принято.'.format(team=team.name))}
    else:
        response = {'success': False,
                    'message': _('Вы уже состоите в команде "{team}".'.format(team=team.name))}
    return response


def decline_invitation(invitation: 'Invitation') -> dict:
    invitation.is_accepted = False
    invitation.save()
    response = {'success': True,
                'message': _('Приглашение отклонено.')}
    return response


def accept_request_to_join(current_user: 'get_user_model()', request_to_join: 'RequestToJoin', team: 'Team', incoming_user: 'get_user_model()') -> tuple[dict, int]:
    if is_team_management(current_user, team):
        if not is_user_in_team(incoming_user, team):
            request_to_join.who_reviewed = current_user
            request_to_join.is_accepted = True
            request_to_join.save()
            UserTeamMembership.objects.create(user=incoming_user, team=team, status=UserTeamMembership.Status.GUEST)
            response = {'success': True,
                        'message': _('Заявка игрока {incoming_user} на вступление в команду "{team}" одобрена.'
                                     .format(incoming_user=incoming_user.username, team=team.name))
                        }
        else:
            response = {'success': False,
                        'message': _('Игрок {incoming_user} уже состоит в команде "{team}".'
                                     .format(incoming_user=incoming_user.username, team=team.name))
                        }
    else:
        response = {'success': False,
                    'message': _('У вас недостаточно прав для рассмотрения заявки вступления игрока {incoming_user} в команду "{team}".'
                                 .format(incoming_user=incoming_user.username, team=team.name))
                    }
    return response, request_to_join.who_reviewed.pk


def decline_request_to_join(current_user: 'get_user_model()', request_to_join: 'RequestToJoin', team: 'Team', requester: 'get_user_model()') -> tuple[dict, int]:
    if is_team_management(current_user, team):
        request_to_join.who_reviewed = current_user
        request_to_join.is_accepted = False
        request_to_join.save()
        response = {'success': True,
                    'message': _('Заявка игрока {requester} на вступление в команду "{team}" отклонена.'
                                 .format(requester=requester.username, team=team.name))
                    }
    else:
        response = {'success': False,
                    'message': _('У вас недостаточно прав для рассмотрения заявки вступления игрока {requester} в команду "{team}".'
                                 .format(requester=requester.username, team=team.name))
                    }
    return response, request_to_join.who_reviewed.pk

