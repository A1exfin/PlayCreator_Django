from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'news'

    def ready(self):
        from django.utils.translation import gettext as _
        self.verbose_name = _('Новости')
