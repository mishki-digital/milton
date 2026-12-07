"""
Form parts for milton's admin forms.

They need ``milton-admin.js`` and ``milton-admin.css``, which a form gets by
adding ``ADMIN_MEDIA`` to its own media.
"""

import json

from django import forms
from django.forms.widgets import Script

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
