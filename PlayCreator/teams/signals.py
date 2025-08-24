from django.utils.text import slugify
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from general_resources.services import get_eng_translite_str
from .models import Team, UserTeamMembership


# @receiver(pre_save, sender=Team)
# def generate_profile_slug(sender, instance, **kwargs):
#     if hasattr(instance, 'slug_field_name'):
#         if not instance.slug:
#             if '.' in instance.slug_field_name:
#                 slug_parts = instance.slug_field_name.split('.')
#                 slug_source_field = getattr(getattr(instance, slug_parts[0]), slug_parts[1])
#                 instance.slug = slugify(get_eng_translite_str(slug_source_field))
#                 instance.save()
#             else:
#                 slug_source_field = getattr(instance, instance.slug_field_name)
#                 instance.slug = slugify(get_eng_translite_str(slug_source_field))
#                 instance.save()