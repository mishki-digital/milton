from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..conf import settings
from ..fields import SettingChoicesField, TagTypeField
from .base import Align, Gap, Justify, MiltonPlugin


class Section(MiltonPlugin):
    class Padding(models.TextChoices):
        TOP = "top", _("Top only")
        BOTTOM = "bottom", _("Bottom only")
        NONE = "none", _("No padding")

    section_type = SettingChoicesField(
        _("Type"),
        setting="MILTON_SECTION_TYPES",
        help_text=_("Determines the template used for this section."),
    )
    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_SECTION_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this section."),
    )
    padding = models.CharField(
        _("Padding"),
        max_length=16,
        choices=Padding.choices,
        blank=True,
        default="",
        help_text=_("Leave empty for padding above and below the section."),
    )
    hidden = models.BooleanField(
        _("Hide"),
        default=False,
        help_text=_("A hidden section is not rendered on the page."),
    )
    tag_type = TagTypeField()

    class Meta:
        verbose_name = _("Section")
        verbose_name_plural = _("Sections")

    def get_short_description(self):
        if self.hidden:
            return gettext("%(label)s (hidden)") % {"label": self.label}
        return self.label

    def add_structureboard_classes(self):
        # django CMS 5.1+: grey out hidden sections in the structure board.
        return "cms-plugin-inactive" if self.hidden else ""


class Row(MiltonPlugin):
    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_ROW_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this row."),
    )
    columns = models.PositiveSmallIntegerField(
        _("Number of columns"),
        null=True,
        blank=True,
        help_text=_("Leave empty to give every child an equal share of the row."),
    )
    gap = models.CharField(
        _("Gap"),
        max_length=8,
        choices=Gap.choices,
        blank=True,
        default="",
        help_text=_("Spacing between columns. Leave empty for the default gap."),
    )
    justify = models.CharField(
        _("Justify items"),
        max_length=16,
        choices=Align.choices,
        blank=True,
        default="",
        help_text=_("Horizontal alignment of the content within each column."),
    )
    align = models.CharField(
        _("Align items"),
        max_length=16,
        choices=Align.choices,
        blank=True,
        default="",
        help_text=_("Vertical alignment of the columns within the row."),
    )
    reverse = models.BooleanField(
        _("Reverse order"),
        default=False,
        help_text=_("Lays the columns out last to first, on every screen size."),
    )
    keep_columns_on_mobile = models.BooleanField(
        _("Keep columns on mobile"),
        default=False,
        help_text=_("Keep columns side by side on small screens instead of stacking them."),
    )
    tag_type = TagTypeField()

    class Meta:
        verbose_name = _("Row")
        verbose_name_plural = _("Rows")

    def clean(self):
        super().clean()
        maximum = settings.MILTON_GRID_COLUMNS
        if self.columns is not None and not 1 <= self.columns <= maximum:
            raise ValidationError(
                {"columns": _("Choose between 1 and %(max)s columns.") % {"max": maximum}}
            )


class Column(MiltonPlugin):
    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_COLUMN_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this column."),
    )
    span = models.PositiveSmallIntegerField(
        _("Width"),
        null=True,
        blank=True,
        help_text=_("Number of grid columns this column spans. Leave empty for one."),
    )
    offset = models.PositiveSmallIntegerField(
        _("Offset"),
        null=True,
        blank=True,
        help_text=_("Number of grid columns to leave empty before this column."),
    )
    justify = models.CharField(
        _("Justify content"),
        max_length=16,
        choices=Justify.choices,
        blank=True,
        default="",
        help_text=_("Vertical distribution of the content within this column."),
    )
    align = models.CharField(
        _("Align items"),
        max_length=16,
        choices=Align.choices,
        blank=True,
        default="",
        help_text=_("Horizontal alignment of the content within this column."),
    )
    tag_type = TagTypeField()

    class Meta:
        verbose_name = _("Column")
        verbose_name_plural = _("Columns")

    def clean(self):
        super().clean()
        maximum = settings.MILTON_GRID_COLUMNS
        errors = {}
        if self.span is not None and not 1 <= self.span <= maximum:
            errors["span"] = _("Choose a width between 1 and %(max)s.") % {"max": maximum}
        if self.offset is not None and self.offset + (self.span or 1) > maximum:
            errors["offset"] = _("Offset and width together exceed the %(max)s grid columns.") % {
                "max": maximum
            }
        if errors:
            raise ValidationError(errors)

    def get_short_description(self):
        parts = [self.label]
        if self.span:
            parts.append(gettext("width %(span)s") % {"span": self.span})
        if self.offset:
            parts.append(gettext("offset %(offset)s") % {"offset": self.offset})
        return ", ".join(part for part in parts if part)


class Flex(MiltonPlugin):
    class Direction(models.TextChoices):
        ROW = "row", _("Row")
        ROW_REVERSE = "row-reverse", _("Row, reversed")
        COLUMN = "column", _("Column")
        COLUMN_REVERSE = "column-reverse", _("Column, reversed")

    class Width(models.TextChoices):
        FULL = "full", _("Full width")
        FIT = "fit", _("Fit content")

    direction = models.CharField(
        _("Direction"),
        max_length=16,
        choices=Direction.choices,
        default=Direction.ROW,
    )
    justify = models.CharField(
        _("Justify content"),
        max_length=16,
        choices=Justify.choices,
        blank=True,
        default="",
        help_text=_("Distribution of the items along the direction."),
    )
    align = models.CharField(
        _("Align items"),
        max_length=16,
        choices=Align.choices,
        blank=True,
        default="",
        help_text=_("Alignment of the items across the direction."),
    )
    gap = models.CharField(
        _("Gap"),
        max_length=8,
        choices=Gap.choices,
        blank=True,
        default="",
        help_text=_("Spacing between items. Leave empty for the default gap."),
    )
    wrap = models.BooleanField(
        _("Wrap"),
        default=False,
        help_text=_("Let items wrap onto a new line when they do not fit."),
    )
    width = models.CharField(
        _("Width"),
        max_length=8,
        choices=Width.choices,
        default=Width.FULL,
    )
    tag_type = TagTypeField()

    class Meta:
        verbose_name = _("Flex layout")
        verbose_name_plural = _("Flex layouts")


class Divider(MiltonPlugin):
    """A thematic break between blocks of content."""

    class Meta:
        verbose_name = _("Divider")
        verbose_name_plural = _("Dividers")
