from django.apps import AppConfig


class PlaybookConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'playbooks'

    def ready(self):
        from django.utils.translation import gettext as _
        import playbooks.signals
        self.verbose_name = _('Плейбуки')
