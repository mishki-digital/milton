from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class MiltonConfig(AppConfig):
    name = "milton"
    verbose_name = _("Milton")
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        from django.core.signals import request_started
        from django.db.models.signals import post_migrate

        from . import checks  # noqa: F401  (registers the system checks)
        from .breakpoints import sync_after_migrate, sync_on_first_request

        # MILTON_BREAKPOINTS is kept as rows of the Breakpoint model.
        post_migrate.connect(sync_after_migrate, sender=self)
        request_started.connect(sync_on_first_request, dispatch_uid="milton.sync_breakpoints")
