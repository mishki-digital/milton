from django.db import models
from django.utils.translation import gettext_lazy as _

from ..fields import SettingChoicesField, SizeSetField
from .base import MiltonPlugin
from .mixins import CaptionMixin, ImageMixin, LinkMixin


class Card(ImageMixin, CaptionMixin, LinkMixin, MiltonPlugin):
    """An optional image above content that comes from child plugins."""

    card_type = SettingChoicesField(
        _("Type"),
        setting="MILTON_CARD_TYPES",
        help_text=_("Determines the template used for this card."),
    )
    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_CARD_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this card."),
    )
    size_set = SizeSetField()
    date = models.DateField(
        _("Date"),
        null=True,
        blank=True,
        help_text=_("Optional date shown with the card."),
    )

    class Meta:
        verbose_name = _("Card")
        verbose_name_plural = _("Cards")

    def get_short_description(self):
        if self.label:
            return self.label
        return self.image.label if self.image_id else ""
