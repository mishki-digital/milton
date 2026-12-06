from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from ..breakpoints import get_bands
from ..conf import settings
from ..helpers import parse_aspect_ratio
from ..images import Size, SizeSet
from .breakpoints import AppliesTo, Breakpoint, ScreensMixin

ASPECT_RATIO_HELP = _("Width to height, written as 3:2. The image is cropped to this shape.")


class Dimensions(models.Model):
    """What a size set and each of its sizes say about an image."""

    width = models.PositiveIntegerField(
        _("Width"),
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text=_("In pixels."),
    )
    height = models.PositiveIntegerField(
        _("Height"),
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text=_("In pixels."),
    )
    aspect_ratio = models.CharField(
        _("Aspect ratio"),
        max_length=16,
        blank=True,
        default="",
        help_text=ASPECT_RATIO_HELP,
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if self.aspect_ratio and parse_aspect_ratio(self.aspect_ratio) is None:
            raise ValidationError(
                {"aspect_ratio": _("Write the aspect ratio as width:height, such as 3:2.")}
            )
        if not (self.width or self.height or self.aspect_ratio):
            raise ValidationError(_("Give a width, a height or an aspect ratio."))

    def get_aspect_ratio(self):
        """The aspect ratio as a number, width divided by height, or ``None``."""
        ratio = parse_aspect_ratio(self.aspect_ratio)
        return ratio[0] / ratio[1] if ratio else None


class ImageSizeSet(Dimensions):
    """
    A size set that was added in the admin.

    The size sets in ``MILTON_SIZE_SETS`` are the site's own and are not
    stored here; these are the ones editors add to them.
    """

    label = models.CharField(
        _("Label"),
        max_length=100,
        help_text=_("What the size set is called in the forms of plugins."),
    )
    name = models.SlugField(
        _("Name"),
        max_length=100,
        unique=True,
        help_text=_("Plugins remember the size set by this name. It cannot be changed later."),
    )

    class Meta:
        verbose_name = _("Size set")
        verbose_name_plural = _("Size sets")
        ordering = ["label"]

    def __str__(self):
        return self.label

    def clean(self):
        super().clean()
        if self.name in settings.MILTON_SIZE_SETS:
            raise ValidationError(
                {"name": _("The site already has a size set of this name. Choose another.")}
            )

    def as_size_set(self):
        """This row as the ``milton.images.SizeSet`` images are rendered with."""
        # Rows read with ``prefetch_related("sizes__breakpoint")`` have these
        # at hand.
        sizes = list(self.sizes.all())
        bands = {}
        if any(size.applies_to != AppliesTo.LOWER for size in sizes):
            # Where a breakpoint's own screens begin depends on the others.
            bands = get_bands(Breakpoint.objects.all())
        return SizeSet(
            name=self.name,
            label=self.label,
            width=self.width,
            height=self.height,
            aspect_ratio=self.get_aspect_ratio(),
            sizes=tuple(
                Size(
                    **size.get_screens(bands.get(size.breakpoint.name)),
                    width=size.width,
                    height=size.height,
                    aspect_ratio=size.get_aspect_ratio(),
                )
                for size in sizes
            ),
        )


class ImageSize(ScreensMixin, Dimensions):  # noqa: DJ008 - __str__ is the mixin's
    """
    Another size, or another crop, on the screens of a breakpoint: on those
    and all narrower ones, on those and all wider ones, or on those alone.
    """

    size_set = models.ForeignKey(
        ImageSizeSet,
        on_delete=models.CASCADE,
        related_name="sizes",
    )

    class Meta:
        verbose_name = _("Size for a breakpoint")
        verbose_name_plural = _("Sizes for breakpoints")
        ordering = ["breakpoint__max_width", "applies_to"]
        constraints = [
            models.UniqueConstraint(
                fields=["size_set", "breakpoint", "applies_to"], name="milton_image_size_unique"
            )
        ]
