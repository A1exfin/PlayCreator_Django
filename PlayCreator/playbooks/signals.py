from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Playbook, PlaybookAccessSettings


# @receiver(post_save, sender=Playbook)
# def create_playbook_settings(sender, instance, created, **kwargs):
#     if created:
#         PlaybookAccessSettings.objects.get_or_create(playbook=instance)
