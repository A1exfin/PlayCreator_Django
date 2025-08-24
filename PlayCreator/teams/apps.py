from django.apps import AppConfig


class TeamsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'teams'

    def ready(self):
        # import teams.signals
        from django.utils.translation import gettext as _
        self.verbose_name = _('Команды')

