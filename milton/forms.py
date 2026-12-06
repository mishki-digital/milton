"""
Form parts for milton's admin forms.

They need ``milton-admin.js`` and ``milton-admin.css``, which a form gets by
adding ``ADMIN_MEDIA`` to its own media.
"""

import json

from django import forms
from django.forms.widgets import Script
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

ADMIN_MEDIA = forms.Media(
    js=[Script("milton/milton-admin.js", type="module")],
    css={"all": ["milton/milton-admin.css"]},
)


def show_when(field, controller, values):
    """
    Show a form field only while another field of the form, ``controller``,
    has one of ``values``: the values as the browser submits them, such as
    ``"true"`` for the "Yes" of a yes/no/default select.

    The admin script hides the field's row, and a fieldset whose rows are all
    hidden. Without the script every field is shown. A hidden field is still
    submitted, so it keeps its value.
    """
    field.widget.attrs["data-milton-show-when"] = json.dumps(
        {"field": controller, "values": list(values)}
    )


class RuleSettingsWidget(forms.Textarea):
    """
    A list of lines, each a setting and its value, edited by the
    ``<milton-rule-settings>`` element. The element keeps them as a JSON
    object in the textarea, which is all there is without the script.
    """

    template_name = "milton/widgets/rule_settings.html"

    def __init__(self, settings, attrs=None):
        self.settings = settings
        super().__init__(attrs={"rows": 3, "cols": 30, **(attrs or {})})

    @property
    def media(self):
        return ADMIN_MEDIA

    def get_schema(self):
        return {
            "settings": [
                {
                    "name": setting.name,
                    "label": str(setting.label),
                    "kind": setting.kind,
                    "choices": [[value, str(label)] for value, label in setting.choices],
                    "unit": setting.unit,
                    "minimum": setting.minimum,
                }
                for setting in self.settings.values()
            ],
            "labels": {
                "setting": gettext("Setting"),
                "value": gettext("Value"),
                "add": gettext("Add setting"),
                "remove": gettext("Remove"),
                "yes": gettext("Yes"),
                "no": gettext("No"),
            },
        }

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["schema"] = self.get_schema()
        return context


class RuleSettingsField(forms.JSONField):
    """
    The settings of a responsive rule: ``{name: value}``, with the names and
    values that ``settings`` allows, a dict of
    ``milton.models.slider.RuleSetting``.
    """

    default_error_messages = {"required": _("Add at least one setting.")}

    def __init__(self, settings, clean_settings, **kwargs):
        self.clean_settings = clean_settings
        kwargs.setdefault("widget", RuleSettingsWidget(settings))
        super().__init__(**kwargs)

    def clean(self, value):
        return self.clean_settings(super().clean(value))
