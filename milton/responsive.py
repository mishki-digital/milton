"""
Responsive rules: what a plugin does differently on some screens.

An editor sets a plugin up for large screens and adds exceptions to it. Each
rule names a breakpoint (see ``milton.breakpoints``), which of its screens it
is for, and one or more settings with another value:

- **and lower**: the screens of the breakpoint and all narrower ones,
- **and above**: its screens and all wider ones,
- **only**: its screens alone.

The rules are stored on the plugin as a JSON list
(``MiltonPlugin.responsive``)::

    [
        {"breakpoint": "md", "applies_to": "lower", "settings": {"columns": 2}},
        {"breakpoint": "sm", "applies_to": "only", "settings": {"visibility": "hidden"}},
    ]

Where several rules change the same setting on a screen, the most specific
rule counts, as ``milton.breakpoints.screens_precedence()`` sorts them: so
"sm and lower" wins over "md and lower" on the smallest screens.

Milton works out which value applies where and writes the CSS for it into the
page, scoped to the plugin: see ``build_rule_styles``. The project's own
stylesheets need nothing for the rules.
"""

import copy
import hashlib
from dataclasses import dataclass
from typing import NamedTuple

from django import forms
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.db import models
from django.utils.text import capfirst
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from .breakpoints import describe_band, get_bands, get_breakpoints, screens_precedence

#: Which screens of a breakpoint a rule is for; the values of
#: ``milton.models.AppliesTo``.
LOWER = "lower"
ABOVE = "above"
ONLY = "only"
APPLIES_TO = (LOWER, ABOVE, ONLY)

# Every plugin has this setting; it does not belong to a model field.
VISIBILITY = "visibility"
HIDDEN = "hidden"
SHOWN_ONLY = "only"
VISIBILITY_CHOICES = (
    (HIDDEN, _("Hide on these screens")),
    (SHOWN_ONLY, _("Show only on these screens")),
)

# What milton's own classes of these names do, for the CSS of the rules. In
# step with frontend/src/styles/_config.scss.
GAPS = {
    "none": "0",
    "sm": "var(--milton-gap-sm, 0.5rem)",
    "md": "var(--milton-gap-md, 1rem)",
    "lg": "var(--milton-gap-lg, 2rem)",
    "xl": "var(--milton-gap-xl, 4rem)",
}
DISTRIBUTION = {
    "start": "flex-start",
    "center": "center",
    "end": "flex-end",
    "between": "space-between",
    "around": "space-around",
    "evenly": "space-evenly",
}
ALIGNMENT = {
    "start": "start",
    "center": "center",
    "end": "end",
    "stretch": "stretch",
    "baseline": "baseline",
}


@dataclass(frozen=True)
class RuleSetting:
    """
    Something a responsive rule can change: ``name`` is the key in a rule's
    settings and, for a plugin's own fields, the name of the model field.
    """

    name: str
    label: str
    #: "choice", "number" or "boolean"
    kind: str
    choices: tuple = ()
    unit: str = ""
    minimum: int = 0
    maximum: int | None = None

    def clean(self, value):
        """The value as it is stored, or a ``ValidationError``."""
        if self.kind == "boolean":
            if isinstance(value, bool):
                return value
        elif self.kind == "choice":
            if isinstance(value, str) and value in dict(self.choices):
                return value
        else:
            if isinstance(value, str) and value.strip().isdigit():
                value = int(value)
            if isinstance(value, int) and not isinstance(value, bool):
                if value < self.minimum:
                    raise ValidationError(
                        _("%(setting)s: enter %(minimum)s or more.")
                        % {"setting": self.label, "minimum": self.minimum}
                    )
                if self.maximum is not None and value > self.maximum:
                    raise ValidationError(
                        _("%(setting)s: enter %(maximum)s or less.")
                        % {"setting": self.label, "maximum": self.maximum}
                    )
                return value
        raise ValidationError(_("%(setting)s: enter a value.") % {"setting": self.label})

    def get_schema(self):
        """The setting as the rules widget reads it."""
        return {
            "name": self.name,
            "label": str(self.label),
            "kind": self.kind,
            "choices": [[value, str(label)] for value, label in self.choices],
            "unit": self.unit,
            "minimum": self.minimum,
            "maximum": self.maximum,
        }


VISIBILITY_SETTING = RuleSetting(VISIBILITY, _("Visibility"), "choice", choices=VISIBILITY_CHOICES)


def setting_for_field(model_field):
    """The ``RuleSetting`` for a model field that rules may change."""
    label = capfirst(model_field.verbose_name)
    if isinstance(model_field, models.BooleanField):
        return RuleSetting(model_field.name, label, "boolean")
    if model_field.choices:
        choices = tuple((value, label) for value, label in model_field.flatchoices if value != "")
        return RuleSetting(model_field.name, label, "choice", choices=choices)
    if isinstance(model_field, models.IntegerField):
        return RuleSetting(model_field.name, label, "number")
    raise ImproperlyConfigured(
        f"{model_field} cannot have responsive rules: only fields with choices, "
        "booleans and integers can."
    )


class Rule(NamedTuple):
    """A stored rule whose breakpoint exists, and the screens it is for."""

    breakpoint: object
    applies_to: str
    settings: dict
    #: The screens, as an exclusive lower and an inclusive upper bound in
    #: pixels, ``None`` for an open end: ``(480, 768)`` is 481 to 768 px.
    after: int | None
    upto: int | None

    def describe(self):
        """The rule's screens in the words of the form, such as "md and lower"."""
        return describe_rule(self.breakpoint.name, self.applies_to)


def describe_rule(name, applies_to):
    labels = {
        LOWER: gettext("%(name)s and lower"),
        ABOVE: gettext("%(name)s and above"),
        ONLY: gettext("%(name)s only"),
    }
    return labels.get(applies_to, labels[LOWER]) % {"name": name}


def get_screens(breakpoint, applies_to, band=None):
    """
    ``(after, upto)`` for a rule on ``breakpoint``; see ``Rule``. ``band``
    is the breakpoint's entry in ``get_bands()``, which "and lower" does not
    need.
    """
    min_width = band[0] if band else None
    after = min_width - 1 if min_width else None
    if applies_to == ABOVE:
        return after, None
    if applies_to == ONLY:
        return after, breakpoint.max_width
    return None, breakpoint.max_width


def parse_rules(stored):
    """
    The well-formed entries of a plugin's stored rules, as
    ``{"breakpoint", "applies_to", "settings"}``. Rules stored in milton
    0.2's shape, ``{breakpoint: {name: value}}``, are read as "and lower".
    """
    if isinstance(stored, dict):
        stored = [
            {"breakpoint": name, "applies_to": LOWER, "settings": values}
            for name, values in stored.items()
        ]
    entries = []
    for entry in stored if isinstance(stored, list) else ():
        if not isinstance(entry, dict):
            continue
        name, settings = entry.get("breakpoint"), entry.get("settings")
        applies_to = entry.get("applies_to", LOWER)
        if isinstance(name, str) and applies_to in APPLIES_TO and isinstance(settings, dict):
            if settings:
                entries.append({"breakpoint": name, "applies_to": applies_to, "settings": settings})
    return entries


def make_rules(entries, breakpoints, bands=None):
    """
    ``Rule`` objects for ``entries`` (see ``parse_rules``) whose breakpoint
    is among ``breakpoints``. ``bands`` is ``get_bands()`` of all
    breakpoints, needed for rules that are not "and lower".
    """
    by_name = {breakpoint.name: breakpoint for breakpoint in breakpoints}
    rules = []
    for entry in entries:
        breakpoint = by_name.get(entry["breakpoint"])
        if breakpoint is None:
            continue
        band = (bands or {}).get(breakpoint.name)
        rules.append(
            Rule(
                breakpoint,
                entry["applies_to"],
                entry["settings"],
                *get_screens(breakpoint, entry["applies_to"], band),
            )
        )
    return rules


def precedence(rule):
    """Sort key for rules, the most specific first."""
    return screens_precedence(rule.after + 1 if rule.after is not None else None, rule.upto)


def split_screens(rules):
    """
    The screens cut into stretches at every edge of a rule: ``[(after,
    upto)]``, narrowest first, from ``(None, first edge)`` to ``(last edge,
    None)``. Each rule covers whole stretches.
    """
    edges = sorted(
        {rule.after for rule in rules if rule.after is not None}
        | {rule.upto for rule in rules if rule.upto is not None}
    )
    starts = [None, *edges]
    ends = [*edges, None]
    return list(zip(starts, ends, strict=True))


def covers(rule, after, upto):
    """Whether ``rule`` is for every screen of the stretch ``(after, upto]``."""
    if rule.after is not None and (after is None or after < rule.after):
        return False
    return rule.upto is None or (upto is not None and upto <= rule.upto)


def resolve(rules, names):
    """
    What the rules make of ``names`` on each stretch of screens: ``[(after,
    upto, {name: value})]``, narrowest screens first. A stretch only has the
    names some rule changes there, each with the value of the most specific
    of those rules.
    """
    ordered = sorted(rules, key=precedence)
    stretches = []
    for after, upto in split_screens(rules):
        values = {}
        for rule in ordered:
            if covers(rule, after, upto):
                for name in names:
                    if name in rule.settings and name not in values:
                        values[name] = rule.settings[name]
        stretches.append((after, upto, values))
    return stretches


# A setting no rule changes on a stretch of screens.
_UNSET = object()


def media_query(after, upto):
    """``(480px < width <= 768px)``, or ``""`` for every screen."""
    if after is not None and upto is not None:
        return f"({after}px < width <= {upto}px)"
    if after is not None:
        return f"(width > {after}px)"
    if upto is not None:
        return f"(width <= {upto}px)"
    return ""


def build_rule_styles(block_class, rules, fields, get_styles):
    """
    The CSS of a plugin's rules, which milton writes into the page.

    ``rules`` are the plugin's ``Rule`` objects, ``fields`` the names of its
    settings that are rendered as CSS and ``get_styles(name, value)`` what a
    value does, as ``{selector suffix: declarations}``.

    Returns ``(scope, css)``: a class for the plugin's element and the CSS
    written for that class, or two empty strings when there is nothing to
    write.

    - For every setting, the screens are split where the value that applies
      changes, so the media queries of one setting never overlap, and the
      most specific rule has its way without depending on the order of the
      CSS.
    - The selectors have two classes, the scope and the block class, so a
      rule wins over milton's own modifier classes.
    - The scope is made from the CSS itself. Plugins with the same rules
      share it, and CSS a page still has from before an edit matches nothing.
    """
    blocks = []
    stretches = resolve(rules, fields)
    for name in fields:
        # Neighbouring stretches with the same value make one media query.
        runs = []
        for after, upto, values in stretches:
            value = values.get(name, _UNSET)
            if runs and runs[-1][2] == value:
                runs[-1][1] = upto
            else:
                runs.append([after, upto, value])
        for after, upto, value in runs:
            if value is _UNSET:
                continue
            for suffix, declarations in (get_styles(name, value) or {}).items():
                blocks.append((media_query(after, upto), suffix, declarations))

    # Every screen a "hide" rule is for is hidden. "Show only" rules count
    # together: the plugin is shown on the screens any of them is for.
    for rule in rules:
        if rule.settings.get(VISIBILITY) == HIDDEN:
            blocks.append((media_query(rule.after, rule.upto), "", "display: none !important"))
    shown = [rule for rule in rules if rule.settings.get(VISIBILITY) == SHOWN_ONLY]
    runs = []
    for after, upto in split_screens(shown) if shown else ():
        if any(covers(rule, after, upto) for rule in shown):
            continue
        if runs and runs[-1][1] == after:
            runs[-1][1] = upto
        else:
            runs.append([after, upto])
    blocks += [(media_query(after, upto), "", "display: none !important") for after, upto in runs]

    if not blocks:
        return "", ""
    digest = hashlib.blake2s(repr((block_class, blocks)).encode(), digest_size=4).hexdigest()
    scope = f"rules-{digest}"
    css = []
    for media, suffix, declarations in blocks:
        rule = f".{scope}.{block_class}{suffix}{{{declarations}}}"
        css.append(f"@media {media}{{{rule}}}" if media else rule)
    return scope, "".join(css)


def clean_errors(instance):
    """The ``ValidationError`` of ``instance.clean()``, or ``None``."""
    try:
        instance.clean()
    except ValidationError as error:
        return error
    return None


def describe_screens(after, upto):
    if after is not None and upto is not None:
        return gettext("On screens from %(min)s to %(max)s px") % {"min": after + 1, "max": upto}
    if after is not None:
        return gettext("On screens from %(min)s px") % {"min": after + 1}
    if upto is not None:
        return gettext("On screens up to %(max)s px") % {"max": upto}
    return gettext("On every screen")


class ResponsiveRulesWidget(forms.Textarea):
    """
    A plugin's responsive rules, edited by the ``<milton-responsive-rules>``
    element: a list of rules, each a breakpoint, the screens of it the rule
    is for and one or more settings with their values. The element keeps
    the rules as JSON in the textarea, which is all there is without the
    script.
    """

    template_name = "milton/widgets/responsive_rules.html"

    def __init__(self, settings=(), breakpoints=(), bands=None, attrs=None):
        self.settings = settings
        self.breakpoints = breakpoints
        self.bands = bands or {}
        super().__init__(attrs={"rows": 4, "cols": 40, **(attrs or {})})

    @property
    def media(self):
        from .forms import ADMIN_MEDIA

        return ADMIN_MEDIA

    def get_schema(self):
        return {
            # Widest first: the order in which editors think about them.
            "breakpoints": [
                {
                    "name": breakpoint.name,
                    "label": describe_band(
                        breakpoint.name,
                        self.bands.get(breakpoint.name, (None, breakpoint.max_width)),
                    ),
                }
                for breakpoint in sorted(
                    self.breakpoints, key=lambda breakpoint: -breakpoint.max_width
                )
            ],
            "appliesTo": [
                [LOWER, gettext("and lower")],
                [ABOVE, gettext("and above")],
                [ONLY, gettext("only")],
            ],
            "settings": [setting.get_schema() for setting in self.settings],
            "labels": {
                "breakpoint": gettext("Breakpoint"),
                "appliesTo": gettext("Applies to"),
                "setting": gettext("Setting"),
                "value": gettext("Value"),
                "addRule": gettext("Add rule"),
                "removeRule": gettext("Remove rule"),
                "addSetting": gettext("Add setting"),
                "removeSetting": gettext("Remove setting"),
                "duplicate": gettext("Another rule is for the same screens."),
                "empty": gettext("No rules: the plugin looks the same on every screen."),
                "yes": gettext("Yes"),
                "no": gettext("No"),
            },
        }

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["schema"] = self.get_schema()
        return context


class ResponsiveRulesField(forms.JSONField):
    """
    A plugin's responsive rules, a list as ``MiltonPlugin.responsive`` stores
    it, with the breakpoints and settings that exist.
    """

    def __init__(self, settings=(), breakpoints=(), bands=None, **kwargs):
        self.settings = {setting.name: setting for setting in settings}
        self.breakpoints = tuple(breakpoints)
        kwargs.setdefault("required", False)
        kwargs.setdefault(
            "widget",
            ResponsiveRulesWidget(tuple(settings), self.breakpoints, bands),
        )
        super().__init__(**kwargs)

    def prepare_value(self, value):
        if isinstance(value, str):
            return value
        return super().prepare_value(parse_rules(value))

    def clean(self, value):
        value = super().clean(value)
        if value in (None, ""):
            return []
        if not isinstance(value, list):
            raise ValidationError(_("Enter a list of rules."))
        names = {breakpoint.name: breakpoint for breakpoint in self.breakpoints}
        errors, cleaned, seen = [], [], set()
        for entry in value:
            if not isinstance(entry, dict):
                raise ValidationError(_("Enter a list of rules."))
            name = entry.get("breakpoint")
            applies_to = entry.get("applies_to", LOWER)
            if name not in names:
                errors.append(ValidationError(_("Unknown breakpoint: %(name)s.") % {"name": name}))
                continue
            if applies_to not in APPLIES_TO:
                applies_to = LOWER
            label = describe_rule(name, applies_to)
            if (name, applies_to) in seen:
                errors.append(
                    ValidationError(
                        _("%(rule)s: there is another rule for these screens.") % {"rule": label}
                    )
                )
                continue
            seen.add((name, applies_to))
            try:
                settings = self.clean_settings(entry.get("settings"))
            except ValidationError as error:
                errors += [ValidationError(f"{label}: {message}") for message in error.messages]
                continue
            cleaned.append({"breakpoint": name, "applies_to": applies_to, "settings": settings})
        if errors:
            raise ValidationError(errors)
        # Widest breakpoint first, then "and lower", "and above", "only".
        cleaned.sort(
            key=lambda entry: (
                -names[entry["breakpoint"]].max_width,
                APPLIES_TO.index(entry["applies_to"]),
            )
        )
        return cleaned

    def clean_settings(self, value):
        """A rule's settings in the order of ``settings``, or a ``ValidationError``."""
        if not isinstance(value, dict) or not value:
            raise ValidationError(_("Add at least one setting."))
        unknown = [name for name in value if name not in self.settings]
        if unknown:
            raise ValidationError(
                _("Unknown setting: %(names)s.") % {"names": ", ".join(map(str, unknown))}
            )
        errors, cleaned = [], {}
        for name, setting in self.settings.items():
            if name in value:
                try:
                    cleaned[name] = setting.clean(value[name])
                except ValidationError as error:
                    errors.append(error)
        if errors:
            raise ValidationError(errors)
        return cleaned


#: The form field of the rules. Not "responsive": the admin will not have a
#: form field named after a model field that cannot be edited.
FORM_FIELD = "responsive_rules"


class ResponsiveFormMixin:
    """Reads and writes ``MiltonPlugin.responsive`` through one form field."""

    # All three are set on the class build_form() creates.
    responsive_fields = ()
    responsive_breakpoints = ()
    responsive_bands = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        names = {breakpoint.name for breakpoint in self.responsive_breakpoints}
        if FORM_FIELD in self.fields:
            # Rules for breakpoints that are gone are dropped on saving.
            self.initial[FORM_FIELD] = [
                entry
                for entry in parse_rules(self.instance.responsive)
                if entry["breakpoint"] in names
            ]

    def _post_clean(self):
        super()._post_clean()
        if FORM_FIELD not in self.fields or FORM_FIELD not in self.cleaned_data:
            return
        entries = self.cleaned_data[FORM_FIELD]
        self.instance.responsive = entries
        self._validate_rules(
            make_rules(entries, self.responsive_breakpoints, self.responsive_bands)
        )

    def _validate_rules(self, rules):
        """
        Run the model's own validation on the plugin as it is on each
        stretch of screens, so a rule cannot ask for more columns than the
        grid has, and a column's width is checked with the offset that
        applies on the same screens.
        """
        if not self.responsive_fields or not rules:
            return
        base = copy.copy(self.instance)
        if clean_errors(base) is not None:
            # The plugin's own fields have errors of their own already.
            return
        reported = set()
        for after, upto, values in resolve(rules, self.responsive_fields):
            if not values:
                continue
            plugin = copy.copy(self.instance)
            for name, value in values.items():
                setattr(plugin, name, value)
            error = clean_errors(plugin)
            if error is None:
                continue
            if hasattr(error, "error_dict"):
                messages = [text for texts in error.message_dict.values() for text in texts]
            else:
                messages = error.messages
            for text in messages:
                message = f"{describe_screens(after, upto)}: {text}"
                if message not in reported:
                    reported.add(message)
                    self.add_error(FORM_FIELD, message)


def build_form(base_form, settings, responsive_fields):
    """
    ``base_form`` with a field for the rules, ``FORM_FIELD``, for ``settings``, a list of
    ``RuleSetting``: those of the plugin's ``responsive_fields`` and the
    visibility. Without breakpoints there is no such field.
    """
    breakpoints = tuple(get_breakpoints())
    bands = get_bands(breakpoints)
    attrs = {
        "responsive_fields": tuple(responsive_fields),
        "responsive_breakpoints": breakpoints,
        "responsive_bands": bands,
    }
    if breakpoints:
        attrs[FORM_FIELD] = ResponsiveRulesField(
            settings=settings,
            breakpoints=breakpoints,
            bands=bands,
            label=_("Rules"),
            help_text=_(
                "Exceptions for some screens. Where two rules change the same "
                "setting on a screen, the one for fewer screens counts."
            ),
        )
    return type(base_form.__name__, (ResponsiveFormMixin, base_form), attrs)


def build_fieldsets(instance, submitted=None):
    """
    The fieldset of the rules field, collapsed while it holds no
    rules: none stored on ``instance`` and none in ``submitted``, the data of
    a form that is shown again with errors.
    """
    if not get_breakpoints():
        return []
    in_use = bool(parse_rules(getattr(instance, "responsive", None)))
    if submitted and submitted.get(FORM_FIELD, "").strip() not in ("", "[]"):
        in_use = True
    return [
        (
            gettext("Responsive rules"),
            {"classes": () if in_use else ("collapse",), "fields": [FORM_FIELD]},
        )
    ]
