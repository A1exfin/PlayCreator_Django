from django.contrib.auth import get_user_model
from django.db import models
from teams.models import Team


class Invitation(models.Model):
    inviter = models.ForeignKey(get_user_model(), on_delete=models.DO_NOTHING, verbose_name='Приглашающий', related_name='invitations_inviter')
    invitee = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Приглашённый', related_name='invitations_invitee')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, verbose_name='Команда', related_name='team_invitations')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    is_accepted = models.BooleanField(verbose_name='Принято?', default=None, blank=True, null=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = 'Приглашение в команду'
        verbose_name_plural = 'Приглашения в команду'
        db_table = 'invitations'


class RequestToJoin(models.Model):
    reviewers = models.ManyToManyField(get_user_model(), verbose_name='Рассматривающие заявку', related_name='requests_reviewer')
    requester = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, verbose_name='Запрашивающий', related_name='requests_requester')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, verbose_name='Команда', related_name='team_requests')
    created_at = models.DateTimeField(verbose_name='Дата отправки', auto_now_add=True)
    who_reviewed = models.ForeignKey(get_user_model(), on_delete=models.DO_NOTHING, verbose_name='Кто рассмотрел?',
                                     default=None, blank=True, null=True, related_name='user_who_review_requests')
    is_accepted = models.BooleanField(verbose_name='Принята?', default=None, blank=True, null=True)

    def __str__(self):
        return f'{self.__class__.__name__}: (pk: {self.pk})'

    class Meta:
        verbose_name = 'Заявка на вступление'
        verbose_name_plural = 'Заявки на вступление'
        db_table = 'requests_to_joining'
