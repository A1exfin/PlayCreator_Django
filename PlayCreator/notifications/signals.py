from django.db.models.signals import pre_save, post_save, m2m_changed, pre_delete
from django.dispatch import receiver
from interaction_with_team.models import Invitation, RequestToJoin
from .models import InviteNotification, RequestNotification


@receiver(post_save, sender=Invitation)
def create_invite_notification(sender, instance, created, **kwargs):
    if created:
        InviteNotification.objects.create(recipient=instance.invitee, invitation=instance)


@receiver(m2m_changed, sender=RequestToJoin.reviewers.through)
def create_request_notification(sender, instance, action, **kwargs):
    if action == 'post_add':
        request_notification = RequestNotification.objects.create(request_to_join=instance)
        recipients = instance.reviewers.all()
        request_notification.recipients.add(*list(user for user in recipients))
