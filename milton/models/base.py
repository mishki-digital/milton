from cms.models.pluginmodel import CMSPlugin
from django.db import models
from django.utils.translation import gettext_lazy as _

from ..breakpoints import get_bands, get_breakpoints, get_site_breakpoints
from ..fields import AttributesField
from ..responsive import LOWER, make_rules, parse_rules


class Justify(models.TextChoices):
    START = "start", _("Start")
    CENTER = "center", _("Center")
    END = "end", _("End")
    BETWEEN = "between", _("Space between")
    AROUND = "around", _("Space around")
    EVENLY = "evenly", _("Space evenly")


class Align(models.TextChoices):
    START = "start", _("Start")
    CENTER = "center", _("Center")
    END = "end", _("End")
    STRETCH = "stretch", _("Stretch")
    BASELINE = "baseline", _("Baseline")


class Gap(models.TextChoices):
    NONE = "none", _("None")
    SMALL = "sm", _("Small")
    MEDIUM = "md", _("Medium")
    LARGE = "lg", _("Large")
    EXTRA_LARGE = "xl", _("Extra large")


class MiltonPlugin(CMSPlugin):
    """Fields every milton plugin shares."""

    label = models.CharField(
        _("Label"),
        max_length=255,
        blank=True,
        default="",
        help_text=_("Optional name, only visible in the structure panel."),
    )
    attributes = AttributesField()
    # [{"breakpoint": "md", "applies_to": "lower", "settings": {"columns": 2}}]:
    # exceptions to the plugin's values on some screens, see milton.responsive.
    # Edited through the field milton.responsive adds to the plugin form.
    responsive = models.JSONField(
        _("Responsive rules"),
        default=list,
        blank=True,
        editable=False,
    )

    class Meta:
        abstract = True

    # All breakpoints, once get_responsive_rules() had to read them.
    _breakpoints = None

    def __str__(self):
        return self.label or str(self.pk)

    def get_responsive_rules(self):
        """
        The plugin's rules as ``milton.responsive.Rule`` objects, in the
        order they are stored. Rules for breakpoints that no longer exist are
        skipped.
        """
        entries = parse_rules(self.responsive)
        if not entries:
            return []
        # The settings say all there is to know about the site's own
        # breakpoints, as far as "and lower" goes; anything else costs a query.
        breakpoints = get_site_breakpoints()
        names = {breakpoint.name for breakpoint in breakpoints}
        if all(entry["applies_to"] == LOWER and entry["breakpoint"] in names for entry in entries):
            return make_rules(entries, breakpoints)
        # Asked once for each plugin object, so once while it is rendered.
        if self._breakpoints is None:
            self._breakpoints = get_breakpoints()
        return make_rules(entries, self._breakpoints, get_bands(self._breakpoints))

    def has_responsive_rule(self, name):
        """Whether any rule changes the setting ``name``."""
        return any(name in rule.settings for rule in self.get_responsive_rules())

    def get_short_description(self):
        return self.label
