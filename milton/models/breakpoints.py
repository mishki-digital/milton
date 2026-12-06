from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..conf import BREAKPOINT_NAME


class Breakpoint(models.Model):
    """
    A named screen width, standing for "screens up to this width".

    The site's own breakpoints are in ``MILTON_BREAKPOINTS`` and are synced
    into rows marked ``from_settings``; editors add the others. See
    ``milton.breakpoints``.
    """

    name = models.CharField(
        _("Name"),
        max_length=32,
        unique=True,
        validators=[
            RegexValidator(
                BREAKPOINT_NAME,
                _("Use lowercase letters and digits only, starting with a letter."),
            )
        ],
        help_text=_(
            "A short name such as tablet: lowercase letters and digits. "
            "Plugins remember their rules by this name. It cannot be changed later."
        ),
    )
    max_width = models.PositiveIntegerField(
        _("Screens up to"),
        validators=[MinValueValidator(1)],
        help_text=_("The widest screen the breakpoint applies to, in pixels."),
    )
    # Set and cleared by milton.breakpoints.sync_breakpoints() alone.
    from_settings = models.BooleanField(_("Set by the site"), default=False, editable=False)

    class Meta:
        verbose_name = _("Breakpoint")
        verbose_name_plural = _("Breakpoints")
        ordering = ["max_width", "name"]

    def __str__(self):
        return gettext("Up to %(width)s px (%(name)s)") % {
            "width": self.max_width,
            "name": self.name,
        }

    def clean(self):
        super().clean()
        if self.max_width:
            twin = Breakpoint.objects.filter(max_width=self.max_width).exclude(pk=self.pk).first()
            if twin:
                raise ValidationError(
                    {
                        "max_width": _("The breakpoint %(name)s has this width already.")
                        % {"name": twin.name}
                    }
                )


class AppliesTo(models.TextChoices):
    """Which screens something is for, counted from a breakpoint."""

    LOWER = "lower", _("and lower")
    ABOVE = "above", _("and above")
    ONLY = "only", _("only")


class ScreensMixin(models.Model):
    """
    For a row that is for the screens of a breakpoint: those and all narrower
    ones, those and all wider ones, or those alone.
    """

    AppliesTo = AppliesTo

    breakpoint = models.ForeignKey(
        Breakpoint,
        on_delete=models.CASCADE,
        related_name="+",
        verbose_name=_("Breakpoint"),
        help_text=_("The screens this is for."),
    )
    applies_to = models.CharField(
        _("Applies to"),
        max_length=8,
        choices=AppliesTo.choices,
        default=AppliesTo.LOWER,
        help_text=_(
            "And lower: the screens of the breakpoint and all narrower ones. "
            "And above: its screens and all wider ones. Only: its screens alone."
        ),
    )

    class Meta:
        abstract = True

    def __str__(self):
        # "md and lower"
        return f"{self.breakpoint.name} {self.get_applies_to_display()}"

    def get_screens(self, band=None):
        """
        The screens the row is for, as ``{"min_width": …, "max_width": …}``
        with ``None`` for an open end. ``band`` is the breakpoint's entry in
        ``milton.breakpoints.get_bands()``, which says where its own screens
        begin; "and lower" does not need it.
        """
        min_width = band[0] if band else None
        max_width = self.breakpoint.max_width
        if self.applies_to == AppliesTo.ABOVE:
            max_width = None
        elif self.applies_to != AppliesTo.ONLY:
            min_width = None
        return {"min_width": min_width, "max_width": max_width}
