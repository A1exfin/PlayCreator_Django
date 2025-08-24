from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        from django.utils.translation import gettext as _
        import accounts.signals
        self.verbose_name = _('Профили пользователей')
