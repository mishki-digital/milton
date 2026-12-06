from django.db import models
from django.utils.translation import gettext_lazy as _
from filer.fields.image import FilerImageField

from ..fields import SettingChoicesField, SizeSetField
from .base import MiltonPlugin
from .mixins import ImageMixin, LinkMixin


class Hero(ImageMixin, LinkMixin, MiltonPlugin):
    """A band with a background image or video behind content from child plugins."""

    class VideoType(models.TextChoices):
        MP4 = "video/mp4", "MP4"
        WEBM = "video/webm", "WebM"
        OGG = "video/ogg", "Ogg"

    hero_type = SettingChoicesField(
        _("Type"),
        setting="MILTON_HERO_TYPES",
        help_text=_("Determines the template used for this hero."),
    )
    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_HERO_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this hero."),
    )
    size_set = SizeSetField()
    full_height = models.BooleanField(
        _("Full height"),
        default=False,
        help_text=_("Make the hero at least as tall as the browser window."),
    )
    video_url = models.URLField(
        _("Background video URL"),
        max_length=2000,
        blank=True,
        default="",
        help_text=_("Address of a video file. It plays muted and in a loop."),
    )
    video_type = models.CharField(
        _("Background video type"),
        max_length=32,
        choices=VideoType.choices,
        blank=True,
        default="",
    )
    video_poster = FilerImageField(
        verbose_name=_("Background video poster"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Shown until the video plays."),
    )

    class Meta:
        verbose_name = _("Hero")
        verbose_name_plural = _("Heroes")

    def get_short_description(self):
        if self.label:
            return self.label
        return self.image.label if self.image_id else ""
