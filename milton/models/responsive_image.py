from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from filer.fields.image import FilerImageField

from ..fields import SettingChoicesField, SizeSetField
from .base import MiltonPlugin
from .mixins import CaptionMixin, ImageMixin, LinkMixin


class ResponsiveImage(ImageMixin, CaptionMixin, LinkMixin, MiltonPlugin):
    class Loading(models.TextChoices):
        LAZY = "lazy", _("Lazy: load when scrolled near")
        EAGER = "eager", _("Eager: load immediately")

    # A responsive image plugin without an image is pointless, so it is required here.
    image = FilerImageField(
        verbose_name=_("Image"),
        null=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    size_set = SizeSetField()
    responsive_image_type = SettingChoicesField(
        _("Type"),
        setting="MILTON_RESPONSIVE_IMAGE_TYPES",
        help_text=_("Determines the template used for this image."),
    )
    loading = models.CharField(
        _("Loading"),
        max_length=8,
        choices=Loading.choices,
        default=Loading.LAZY,
        help_text=_("Use eager loading only for images visible without scrolling."),
    )

    class Meta:
        verbose_name = _("Responsive image")
        verbose_name_plural = _("Responsive images")

    def __str__(self):
        return self.label or self.get_short_description()

    def get_short_description(self):
        if self.label:
            return self.label
        if self.image_id is None:
            return gettext("<image is missing>")
        return self.image.label


class ResponsiveImageOverlay(MiltonPlugin):
    """Content laid over a responsive image, such as a title or a badge."""

    class Placement(models.TextChoices):
        TOP_LEFT = "top-left", _("Top left")
        TOP_CENTER = "top-center", _("Top center")
        TOP_RIGHT = "top-right", _("Top right")
        CENTER_LEFT = "center-left", _("Center left")
        CENTER = "center", _("Center")
        CENTER_RIGHT = "center-right", _("Center right")
        BOTTOM_LEFT = "bottom-left", _("Bottom left")
        BOTTOM_CENTER = "bottom-center", _("Bottom center")
        BOTTOM_RIGHT = "bottom-right", _("Bottom right")

    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this overlay."),
    )
    # Not "position": CMSPlugin uses that name for the plugin's order.
    placement = models.CharField(
        _("Position"),
        max_length=16,
        choices=Placement.choices,
        default=Placement.CENTER,
        help_text=_("Where the content sits on the image."),
    )

    class Meta:
        verbose_name = _("Responsive image overlay")
        verbose_name_plural = _("Responsive image overlays")

    def get_short_description(self):
        return self.label or self.get_placement_display()
