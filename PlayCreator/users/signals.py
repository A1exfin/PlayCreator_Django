from django.utils.text import slugify
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from users.models import Profile
from django.contrib.auth.models import User


# @receiver(pre_save)
# def generate_slug(sender, instance, **kwargs):
#     if hasattr(instance, 'slug_field_name'):
#         if not instance.slug:
#             slug_source_field = getattr(instance, instance.slug_field_name)
#             instance.slug = f'{slugify(slug_source_field)}-{instance.id}'




@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=Profile)
def generate_profile_slug(sender, instance, **kwargs):
    if hasattr(instance, 'slug_field_name'):
        if not instance.slug:
            if '.' in instance.slug_field_name:
                slug_parts = instance.slug_field_name.split('.')
                slug_source_field = getattr(getattr(instance, slug_parts[0]), slug_parts[1])
                instance.slug = f'{slugify(slug_source_field)}-{instance.id}'
                instance.save()
            else:
                slug_source_field = getattr(instance, instance.slug_field_name)
                instance.slug = f'{slugify(slug_source_field)}-{instance.id}'
                instance.save()