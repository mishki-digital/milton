from django.db import models
from django.utils.translation import gettext_lazy as _

from .base import MiltonPlugin


class Collapsible(MiltonPlugin):
    trigger_text = models.CharField(
        _("Trigger text"),
        max_length=255,
        blank=True,
        default="",
        help_text=_("Shown as the trigger unless a Collapsible trigger plugin is added."),
    )
    is_open = models.BooleanField(
        _("Initially open"),
        default=False,
    )
    group = models.SlugField(
        _("Group"),
        max_length=64,
        blank=True,
        default="",
        help_text=_("Collapsibles sharing a group act as an accordion: only one is open."),
    )
    anchor = models.SlugField(
        _("Anchor"),
        max_length=64,
        blank=True,
        default="",
        help_text=_(
            "Makes this collapsible linkable as #anchor. Following the link opens it, "
            "and opening it updates the page address."
        ),
    )

    class Meta:
        verbose_name = _("Collapsible")
        verbose_name_plural = _("Collapsibles")

    def __str__(self):
        return self.label or self.trigger_text or str(self.pk)

    def get_short_description(self):
        return self.label or self.trigger_text
