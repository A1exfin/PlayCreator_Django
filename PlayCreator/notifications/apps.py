from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'notifications'

    def ready(self):
        from django.utils.translation import gettext as _
        import notifications.signals
        self.verbose_name = _('Уведомления пользователей')