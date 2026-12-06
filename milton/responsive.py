"""
Responsive rules: what a plugin does differently on smaller screens.

An editor sets a plugin up for large screens. For every breakpoint (see
``milton.breakpoints``) the plugin form then offers the plugin's responsive
fields a second time, for "screens up to" that width. A field left empty there
keeps the value from larger screens, so rules build on each other from the
widest breakpoint down.

The rules are stored on the plugin as JSON (``MiltonPlugin.responsive``)::

    {"md": {"columns": 2}, "sm": {"columns": 1, "visibility": "hidden"}}

Milton renders them as classes. The project writes the media queries that
give the classes their effect:

- ``<block>--<breakpoint>-<modifier>``, such as ``milton-row--md-columns-2``:
  the modifier applies on screens up to the breakpoint.
- ``milton-hidden--<breakpoint>``: hidden on screens up to the breakpoint.
- ``milton-only--<breakpoint>``: hidden on screens wider than the breakpoint.

That works for the site's own breakpoints, which the project's CSS knows. For
a rule on a breakpoint an editor added, no such media query can exist, so
milton writes the CSS of that rule into the page itself: see
``build_rule_styles``.
"""

import copy
import hashlib

from django import forms
from django.contrib.admin.widgets import AdminIntegerFieldWidget
from django.core.exceptions import NON_FIELD_ERRORS, ImproperlyConfigured, ValidationError
from django.db import models
from django.utils.text import capfirst
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from .breakpoints import get_breakpoints

# Every plugin has this rule; it does not belong to a model field.
VISIBILITY = "visibility"
HIDDEN = "hidden"
ONLY = "only"
VISIBILITY_CHOICES = [
    (HIDDEN, _("Hide on these screens")),
    (ONLY, _("Show only on these screens")),
]

UNCHANGED = _("As on larger screens")

# What milton's own classes of these names do, for the CSS of rules on the
# editors' breakpoints. In step with frontend/src/styles/_config.scss.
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


def form_field_name(breakpoint, name):
    return f"responsive__{breakpoint.name}__{name}"


def breakpoint_label(breakpoint):
    return gettext("Screens up to %(width)s px (%(name)s)") % {
        "width": breakpoint.max_width,
        "name": breakpoint.name,
    }


def build_form_field(model_field):
    """The form field that overrides ``model_field`` on a breakpoint."""
    label = capfirst(model_field.verbose_name)
    if isinstance(model_field, models.BooleanField):
        return forms.TypedChoiceField(
            label=label,
            required=False,
            choices=[("", UNCHANGED), ("yes", _("Yes")), ("no", _("No"))],
            coerce=lambda value: value == "yes",
            empty_value=None,
        )
    if model_field.choices:
        return forms.ChoiceField(
            label=label,
            required=False,
            choices=[("", UNCHANGED), *model_field.flatchoices],
        )
    if isinstance(model_field, models.IntegerField):
        # The admin's own widget, so the field looks like the one it overrides.
        return forms.IntegerField(
            label=label, required=False, min_value=0, widget=AdminIntegerFieldWidget
        )
    raise ImproperlyConfigured(
        f"{model_field} cannot have responsive rules: only fields with choices, "
        "booleans and integers can."
    )


def clean_errors(instance):
    """The ``ValidationError`` of ``instance.clean()``, or ``None``."""
    try:
        instance.clean()
    except ValidationError as error:
        return error
    return None


class ResponsiveFormMixin:
    """Reads and writes ``MiltonPlugin.responsive`` through one field per rule."""

    # Both are set on the class build_form() creates.
    responsive_fields = ()
    responsive_breakpoints = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stored = self.instance.responsive
        stored = stored if isinstance(stored, dict) else {}
        for breakpoint in self.responsive_breakpoints:
            values = stored.get(breakpoint.name)
            for name, value in (values if isinstance(values, dict) else {}).items():
                key = form_field_name(breakpoint, name)
                if key in self.fields:
                    if isinstance(value, bool):
                        value = "yes" if value else "no"
                    self.initial[key] = value

    def _post_clean(self):
        super()._post_clean()
        rules = {}
        for breakpoint in self.responsive_breakpoints:
            values = {}
            for name in (*self.responsive_fields, VISIBILITY):
                value = self.cleaned_data.get(form_field_name(breakpoint, name))
                if value is not None and value != "":
                    values[name] = value
            if values:
                rules[breakpoint.name] = values
        self.instance.responsive = rules
        self._validate_rules(rules)

    def _validate_rules(self, rules):
        """
        Run the model's own validation on the plugin as it is at each
        breakpoint, so a rule cannot ask for more columns than the grid has.
        """
        # A copy that takes on the rules one by one, widest breakpoint first.
        plugin = copy.copy(self.instance)
        was_valid = clean_errors(plugin) is None
        for breakpoint in reversed(self.responsive_breakpoints):
            values = rules.get(breakpoint.name, {})
            changed = [name for name in self.responsive_fields if name in values]
            for name in changed:
                setattr(plugin, name, values[name])
            error = clean_errors(plugin)
            # An error that was there before this rule has been reported already.
            if error is not None and was_valid and changed:
                if hasattr(error, "error_dict"):
                    messages = error.message_dict
                else:
                    messages = {NON_FIELD_ERRORS: error.messages}
                for name, texts in messages.items():
                    target = name if name in changed else changed[0]
                    for text in texts:
                        self.add_error(form_field_name(breakpoint, target), text)
            was_valid = error is None


def build_form(base_form, model, responsive_fields):
    """
    ``base_form`` with a field for every responsive field on every breakpoint,
    plus the visibility rule.
    """
    breakpoints = tuple(get_breakpoints())
    responsive_fields = tuple(responsive_fields)
    attrs = {
        "responsive_fields": responsive_fields,
        "responsive_breakpoints": breakpoints,
    }
    for breakpoint in breakpoints:
        for name in responsive_fields:
            attrs[form_field_name(breakpoint, name)] = build_form_field(model._meta.get_field(name))
        attrs[form_field_name(breakpoint, VISIBILITY)] = forms.ChoiceField(
            # Without other rules all breakpoints share one fieldset, so the
            # label has to say which screens the field is about.
            label=_("Visibility") if responsive_fields else breakpoint_label(breakpoint),
            required=False,
            choices=[("", "---------"), *VISIBILITY_CHOICES],
        )
    return type(base_form.__name__, (ResponsiveFormMixin, base_form), attrs)


def build_fieldsets(instance, responsive_fields, submitted=None, title=None):
    """
    The fieldsets for the fields build_form() adds: one per breakpoint, widest
    first, or a single one for a plugin whose only rule is visibility. That
    one is called "Responsive rules", or ``title``.

    A fieldset is collapsed while it holds no rules: none stored on
    ``instance`` and none in ``submitted``, the data of a form that is shown
    again with errors.
    """
    breakpoints = list(reversed(get_breakpoints()))
    if not breakpoints:
        return []
    stored = getattr(instance, "responsive", None)
    stored = stored if isinstance(stored, dict) else {}
    in_use = {name for name, values in stored.items() if values}
    for breakpoint in breakpoints:
        prefix = form_field_name(breakpoint, "")
        if any(key.startswith(prefix) and value for key, value in (submitted or {}).items()):
            in_use.add(breakpoint.name)

    def classes(*names):
        return () if in_use.intersection(names) else ("collapse",)

    if not responsive_fields:
        return [
            (
                title or gettext("Responsive rules"),
                {
                    "classes": classes(*(breakpoint.name for breakpoint in breakpoints)),
                    "fields": [
                        form_field_name(breakpoint, VISIBILITY) for breakpoint in breakpoints
                    ],
                },
            )
        ]
    return [
        (
            breakpoint_label(breakpoint),
            {
                "classes": classes(breakpoint.name),
                "description": gettext(
                    "What differs on screens up to this width. "
                    "Fields left empty keep the value from larger screens."
                ),
                "fields": [
                    form_field_name(breakpoint, name) for name in (*responsive_fields, VISIBILITY)
                ],
            },
        )
        for breakpoint in breakpoints
    ]


def rule_modifier(name, value):
    """``("columns", 2)`` → ``columns-2``; ``("reverse", False)`` → ``no-reverse``."""
    slug = name.replace("_", "-")
    if isinstance(value, bool):
        return slug if value else f"no-{slug}"
    return f"{slug}-{value}"


def build_rule_styles(block_class, rules, fields, get_styles):
    """
    The CSS for a plugin's rules on breakpoints that editors added, for which
    the project's CSS has no media queries.

    ``rules`` are the plugin's ``(breakpoint, values)``, widest first,
    ``fields`` its responsive fields and ``get_styles(name, value)`` what a
    rule does, as ``{selector suffix: declarations}``.

    Returns ``(scope, css)``: a class for the plugin's element and the CSS
    that is written for that class, or two empty strings when there is
    nothing to write. Rules on the site's own breakpoints are left to the
    project, as are rules ``get_styles`` has no answer for.

    How the CSS fits in with the project's:

    - Its selectors have two classes, so a rule here wins over the class of a
      wider breakpoint in the project's CSS, wherever that is loaded.
    - A rule ends where the next narrower breakpoint has a rule for the same
      field, so that one applies there, whoever wrote its CSS.
    - The scope is made from the CSS itself. Plugins with the same rules
      share it, and CSS a page still has from before an edit matches nothing.
    """
    blocks = []
    for index, (breakpoint, values) in enumerate(rules):
        if breakpoint.from_settings:
            continue
        width = int(breakpoint.max_width)
        for name in fields:
            if name not in values:
                continue
            styles = get_styles(name, values[name])
            if not styles:
                continue
            below = next(
                (
                    int(narrower.max_width)
                    for narrower, other in rules[index + 1 :]
                    if name in other
                ),
                None,
            )
            media = (
                f"(width <= {width}px)" if below is None else f"({below}px < width <= {width}px)"
            )
            blocks += [(media, suffix, declarations) for suffix, declarations in styles.items()]
        visibility = values.get(VISIBILITY)
        if visibility == HIDDEN:
            blocks.append((f"(width <= {width}px)", "", "display: none !important"))
        elif visibility == ONLY:
            blocks.append((f"(width > {width}px)", "", "display: none !important"))
    if not blocks:
        return "", ""

    digest = hashlib.blake2s(repr((block_class, blocks)).encode(), digest_size=4).hexdigest()
    scope = f"milton-rules-{digest}"
    css = "".join(
        f"@media {media}{{.{scope}.{block_class}{suffix}{{{declarations}}}}}"
        for media, suffix, declarations in blocks
    )
    return scope, css
