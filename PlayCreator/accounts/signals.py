from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.timezone import now, timedelta

from allauth.account.signals import email_confirmation_sent, email_confirmed

from .models import Profile, ProfilePrivacySettings, EmailConfirmationLink
from general_resources.services import get_eng_translite_str
from Config import settings


@receiver(post_save, sender=get_user_model())
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        profile = Profile.objects.create(user=instance)
        ProfilePrivacySettings.objects.create(profile=profile)


@receiver(post_save, sender=Profile)
def generate_profile_slug(sender, instance, **kwargs):
    if not instance.slug:
        instance.slug = slugify(get_eng_translite_str(instance.user.username))
        instance.save()


@receiver(email_confirmation_sent)
def save_email_conformation_sent_time(request, confirmation, signup, *args, **kwargs):
    link_expiry = now() + timedelta(days=settings.ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS)
    EmailConfirmationLink.objects.update_or_create(defaults={'link_expiry': link_expiry}, email=confirmation.email_address)


@receiver(email_confirmed)
def delete_email_conformation_sent_time(request, email_address, *args, **kwargs):
    try:
        confirmation = EmailConfirmationLink.objects.get(email=email_address)
        confirmation.delete()
    except EmailConfirmationLink.DoesNotExist:
        pass

