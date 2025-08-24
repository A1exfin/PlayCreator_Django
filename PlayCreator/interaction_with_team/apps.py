from django.apps import AppConfig


class EnterLeaveConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'interaction_with_team'

    def ready(self):
        from django.utils.translation import gettext as _
        self.verbose_name = _('Вступление в команду')