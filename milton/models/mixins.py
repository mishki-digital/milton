"""Field groups shared by several plugins."""

from django.db import models
from django.utils.translation import gettext_lazy as _
from djangocms_link.fields import LinkField
from filer.fields.image import FilerImageField

from ..images import get_image_caption


class ImageMixin(models.Model):
    """An optional filer image with alternative text."""

    image = FilerImageField(
        verbose_name=_("Image"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    alt_text = models.CharField(
        _("Alternative text"),
        max_length=255,
        blank=True,
        default="",
        help_text=_("Describes the image for screen readers. Defaults to the file's own text."),
    )

    class Meta:
        abstract = True

    def get_alt_text(self):
        return self.alt_text or getattr(self.image, "default_alt_text", None) or ""


class CaptionMixin(models.Model):
    """A caption for the image of an ``ImageMixin`` model."""

    caption = models.TextField(
        _("Caption"),
        blank=True,
        default="",
        help_text=_("Description, attribution or copyright. Defaults to the file's caption."),
    )

    class Meta:
        abstract = True

    def get_caption(self):
        return get_image_caption(self.image, self.caption)


class LinkMixin(models.Model):
    """An optional link wrapped around the plugin's content."""

    class LinkTarget(models.TextChoices):
        BLANK = "_blank", _("Open in a new window")

    link = LinkField(_("Link"), blank=True)
    link_target = models.CharField(
        _("Link target"),
        max_length=16,
        choices=LinkTarget.choices,
        blank=True,
        default="",
    )

    class Meta:
        abstract = True

    def get_link_url(self):
        return (self.link.url if self.link else "") or ""
