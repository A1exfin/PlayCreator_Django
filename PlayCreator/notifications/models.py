from django.contrib.auth import get_user_model
from django.db import models
from teams.models import Team
from interaction_with_team.models import Invitation, RequestToJoin


class InviteNotification(models.Model):
    '''Уведомление о приглашении в команду.
    Отправляется приглашённому игроку, при приглашении его в команду, главой команды или тренерами этой команды'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='inv_notifications_recipient')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    invitation = models.OneToOneField(Invitation, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='invite_notification')
    reviewed = models.BooleanField(verbose_name='Просмотренно?', default=False)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '01. Уведомление о приглашении в команду'
        verbose_name_plural = '01. Уведомления о приглашениях в команду'
        db_table = 'notifications_invite'


class InvitationAcceptedNotification(models.Model):
    '''Уведомление о приёме приглашения в команду игроком, которому это приглашение отправили.
    Отправляется главе команды и тренерам этой команды.'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='inv_acc_notifications_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    invitation = models.ForeignKey(Invitation, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='inv_acc_notifications')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '02. Уведомление о приёме приглашения в команду'
        verbose_name_plural = '02. Уведомления о приёме приглашения в команду'
        db_table = 'notifications_invitation_accepted'


class InvitationDeclinedNotification(models.Model):
    '''Уведомление об отклонении приглашения в команду игроком, которому это приглашение отправили.
    Отправляется игроку (тренеру или главе команды), который это приглашение отправлял.'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='inv_dec_notifications_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    invitation = models.ForeignKey(Invitation, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='inv_dec_notifications')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '03. Уведомление об отклонении приглашения в команду'
        verbose_name_plural = '03. Уведомления об отклонении приглашения в команду'
        db_table = 'notifications_invitation_declined'


class RequestNotification(models.Model):
    '''Уведомление о заявке на вступление в команду.
    Отправляется главе команды и тренерам (одно для всех), игроком желающим вступить в команду'''
    recipients = models.ManyToManyField(get_user_model(), verbose_name='Адресаты', related_name='req_notifications_rec')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    request_to_join = models.OneToOneField(RequestToJoin, on_delete=models.CASCADE, verbose_name='Запрос на вступление', related_name='request_notification')
    reviewed = models.BooleanField(verbose_name='Просмотренно?', default=False)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '04. Уведомление о заявке на вступление в команду'
        verbose_name_plural = '04. Уведомления о заявках на вступление в команду'
        db_table = 'notifications_request'


class RequestAcceptedNotificationForReviewers(models.Model):
    '''Уведомления об одобрении заявки на вступление игрока в команду.
    Отправляется руководству команды (глава команды и тренеры), кроме того кто эту заявку одобрил'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='req_acc_notifications_for_reviewers_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    request_to_join = models.ForeignKey(RequestToJoin, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='req_acc_notifications_for_reviewers')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '05. Уведомление об одобрении заявки вступления в команду (для руководителей)'
        verbose_name_plural = '05. Уведомления об одобрении заявки вступления в команду (для руководителей)'
        db_table = 'notifications_request_acc_rev'


class RequestAcceptedNotificationForRequester(models.Model):
    '''Уведомления об одобрении заявки на вступление игрока в команду.
    Отправляется игроку который эту заявку подавал'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='req_acc_notifications_for_requester_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    request_to_join = models.ForeignKey(RequestToJoin, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='req_acc_notifications_for_requester')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '06. Уведомление об одобрении заявки вступления в команду (для отправивщего заявку)'
        verbose_name_plural = '06. Уведомления об одобрении заявки вступления в команду (для отправившего заявку)'
        db_table = 'notifications_request_acc_req'


class RequestDeclinedNotificationForReviewers(models.Model):
    '''Уведомления об отклонении заявки на вступление игрока в команду.
    Отправляется руководству команды (глава команды и тренеры), кроме того кто эту заявку отклонил'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='req_dec_notifications_for_reviewers_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    request_to_join = models.ForeignKey(RequestToJoin, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='req_dec_notifications_for_reviewers')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '07. Уведомление об отклонении заявки вступления в команду (для руководителей)'
        verbose_name_plural = '07. Уведомления об отклонении заявки вступления в команду (для руководителей)'
        db_table = 'notifications_request_dec_rev'


class RequestDeclinedNotificationForRequester(models.Model):
    '''Уведомления об отклонении заявки на вступление игрока в команду.
    Отправляется игроку который эту заявку отправлял'''
    recipient = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Адресат', related_name='req_dec_notifications_for_requester_recipient')
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    request_to_join = models.ForeignKey(RequestToJoin, on_delete=models.CASCADE, verbose_name='Приглашение', related_name='req_dec_notifications_for_requester')

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '08. Уведомление об отклонении заявки вступления в команду (для отправившего заявку)'
        verbose_name_plural = '08. Уведомления об отклонении заявки вступления в команду (для отправившего заявку)'
        db_table = 'notifications_request_dec_req'


class KickOutNotificationForKickedUser(models.Model):
    '''Уведомления об исключении игрока из команды.
    Отправляется исключённому игроку'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='kick_out_notification_for_kicked_user_recipient')
    who_kicked_out = models.ForeignKey(get_user_model(), verbose_name='Кто исключил', on_delete=models.DO_NOTHING, related_name='kick_out_notification_for_kicked_user_who_kicked_out')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='kick_out_notification_for_kicked_user_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '09. Уведомление об исключении (для исключённого)'
        verbose_name_plural = '09. Уведомления об исключении (для исключённого)'
        db_table = 'notifications_kick_out_for_kicked_user'


class KickOutNotificationForTeamManagement(models.Model):
    '''Уведомления об исключении игрока из команды.
    Отправляется правлению команды, за исключением исключившего игрока'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='kick_out_notification_for_management_recipient')
    kicked_player = models.ForeignKey(get_user_model(), verbose_name='Исключённый игрок', on_delete=models.DO_NOTHING, related_name='kick_out_notification_for_management_kicked_player')
    who_kicked_out = models.ForeignKey(get_user_model(), verbose_name='Кто исключил', on_delete=models.DO_NOTHING, related_name='kick_out_notification_for_management_who_kicked_out')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='kick_out_notification_for_management_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '10. Уведомление об исключении (для правления команды)'
        verbose_name_plural = '10. Уведомления об исключении (для правления команды)'
        db_table = 'notifications_kick_out_for_management'


class LeaveTeamNotification(models.Model):
    '''Уведомление об уходе игрока из команды.
    Отправляется правлению команды'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='leave_notification_recipient')
    who_leave = models.ForeignKey(get_user_model(), verbose_name='Кто вышел', on_delete=models.DO_NOTHING, related_name='leave_notification_who_leave')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='leave_notification_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '11. Уведомление о выходе игрока из команды'
        verbose_name_plural = '11. Уведомления о выходе игрока из команды'
        db_table = 'notifications_leave_team'


class NewHeadNotificationForPlayers(models.Model):
    '''Уведомление о назначении нового главы команды.
    Отправляется всем игрокам команды, за исключением нового и предыдущего глав команды.'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='new_head_notification_for_players_recipient')
    last_head = models.ForeignKey(get_user_model(), verbose_name='Прошлый глава', on_delete=models.DO_NOTHING, related_name='new_head_notification_for_players_last_head')
    new_head = models.ForeignKey(get_user_model(), verbose_name='Новый глава', on_delete=models.DO_NOTHING, related_name='new_head_notification_for_players_new_head')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='new_head_notification_for_players_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '12. Уведомление о назначении нового главы (для игроков)'
        verbose_name_plural = '12. Уведомления о назначении нового главы (для игроков)'
        db_table = 'notifications_new_head_for_players'


class NewHeadNotificationForNewHead(models.Model):
    '''Уведомление о назначении нового главы команды.
    Отправляется новому главе команды.'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='new_head_notification_for_new_head_recipient')
    last_head = models.ForeignKey(get_user_model(), verbose_name='Прошлый глава', on_delete=models.DO_NOTHING, related_name='new_head_notification_for_new_head_last_head')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='new_head_notification_for_new_head_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '13. Уведомление о назначении нового главы (для главы)'
        verbose_name_plural = '13. Уведомления о назначении нового главы (для главы)'
        db_table = 'notifications_new_head_for_new_head'


class TeamDisbandedNotification(models.Model):
    '''Уведомление о роспуске команды.
    Отправляется всем игрокам команды.'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='team_disbanded_notification_recipient')
    who_disbanded = models.ForeignKey(get_user_model(), verbose_name='Кто распустил', on_delete=models.DO_NOTHING, related_name='team_disbanded_notification_who_disbanded')
    team_name = models.CharField(max_length=100, verbose_name='Команда', null=False, blank=False)
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '14. Уведомление о роспуске команды'
        verbose_name_plural = '14. Уведомления о роспуске команды'
        db_table = 'notifications_team_disbanded'


class AccountDeletedAndKickedFromTeam(models.Model):
    '''Уведомление об удалении аккаунта и исключении из команды.
    Отправляется правлению команды.'''
    recipient = models.ForeignKey(get_user_model(), verbose_name='Адресат', on_delete=models.CASCADE, related_name='account_deleted_and_kicked_notification_recipient')
    who_delete = models.ForeignKey(get_user_model(), verbose_name='Кто удалил', on_delete=models.DO_NOTHING, related_name='account_deleted_and_kicked_notification_who_delete')
    team = models.ForeignKey(Team, verbose_name='Команда', on_delete=models.CASCADE, related_name='account_deleted_and_kicked_team')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    viewed = models.BooleanField(verbose_name='Просмотренно?', default=False, blank=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = '15. Уведомление об удалении аккаунта'
        verbose_name_plural = '15. Уведомления об удалении аккаунта'
        db_table = 'notifications_account_deleted'
