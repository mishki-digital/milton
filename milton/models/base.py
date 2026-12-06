from cms.models.pluginmodel import CMSPlugin
from django.db import models
from django.utils.translation import gettext_lazy as _

from ..breakpoints import get_breakpoints, get_site_breakpoints
from ..fields import AttributesField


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
    # {"md": {"columns": 2, "visibility": "hidden"}, ...}: per breakpoint name,
    # the values that differ on screens up to that width. Edited through the
    # fields milton.responsive adds to the plugin form.
    responsive = models.JSONField(
        _("Responsive rules"),
        default=dict,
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
        ``(breakpoint, values)`` for every breakpoint this plugin has rules
        for, widest first: the order in which the rules build on each other.
        Rules for breakpoints that no longer exist are skipped.
        """
        stored = self.responsive if isinstance(self.responsive, dict) else {}
        stored = {name: values for name, values in stored.items() if values}
        if not stored:
            return []
        # The settings say all there is to know about the site's own
        # breakpoints; only rules for others cost a query.
        breakpoints = get_site_breakpoints()
        if not stored.keys() <= {breakpoint.name for breakpoint in breakpoints}:
            # Asked once for each plugin object, so once while it is rendered.
            if self._breakpoints is None:
                self._breakpoints = get_breakpoints()
            breakpoints = self._breakpoints
        rules = []
        for breakpoint in reversed(breakpoints):
            values = stored.get(breakpoint.name)
            if isinstance(values, dict) and values:
                rules.append((breakpoint, values))
        return rules

    def has_responsive_rule(self, name):
        """Whether any breakpoint changes the field ``name``."""
        return any(name in values for _breakpoint, values in self.get_responsive_rules())

    def get_short_description(self):
        return self.label
