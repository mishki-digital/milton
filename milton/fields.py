import copy
from typing import NamedTuple

from django import forms
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import capfirst
from django.utils.translation import gettext_lazy as _
from djangocms_attributes_field.fields import AttributesField as BaseAttributesField

from .conf import get_setting, settings
from .images import get_size_set_choices


class AttributesField(BaseAttributesField):
    """An optional attributes field with milton's default label and help text."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("verbose_name", _("Attributes"))
        kwargs.setdefault("blank", True)
        kwargs.setdefault(
            "help_text", _("Additional HTML attributes for the element, such as a class.")
        )
        super().__init__(*args, **kwargs)


class TagTypeField(models.CharField):
    """The HTML tag a layout plugin renders as, limited to MILTON_TAG_CHOICES."""

    def __init__(self, *args, **kwargs):
        tags = tuple(settings.MILTON_TAG_CHOICES)
        kwargs.setdefault("verbose_name", _("Tag type"))
        kwargs.setdefault("max_length", 32)
        kwargs.setdefault("help_text", _("HTML tag used to render this element."))
        kwargs["choices"] = tuple((tag, tag) for tag in tags)
        kwargs.setdefault("default", tags[0] if tags else "div")
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        # Choices and default follow the project's settings, so they are kept
        # out of migrations.
        name, path, args, kwargs = super().deconstruct()
        kwargs.pop("choices", None)
        kwargs.pop("default", None)
        return name, path, args, kwargs


class Option(NamedTuple):
    value: str
    label: str
    template: str = ""


class SettingChoicesField(models.CharField):
    """
    A CharField whose options are read from a Django setting at runtime.

    Each entry of the setting is ``(value, label)`` or, for template variants,
    ``(value, label, template)``. A bare string is accepted as a value and gets
    a label derived from it.

    The field adds no database-level choices, so changing the setting never
    needs a migration. In forms it renders as a select, or as a hidden input
    when there is nothing to choose: fewer than two options, or none at all
    when ``include_blank`` is set.

    ``get_<field_name>_template(default="")`` is added to the model and returns
    the template of the stored value.
    """

    def __init__(self, *args, setting="", include_blank=False, **kwargs):
        self.setting = setting
        self.include_blank = include_blank
        kwargs.setdefault("max_length", 100)
        kwargs.setdefault("blank", True)
        kwargs.setdefault("default", "")
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        if self.setting:
            kwargs["setting"] = self.setting
        if self.include_blank:
            kwargs["include_blank"] = True
        return name, path, args, kwargs

    def get_options(self):
        options = []
        for entry in get_setting(self.setting, ()) if self.setting else ():
            if isinstance(entry, str):
                entry = (entry, entry.replace("_", " ").replace("-", " ").title())
            options.append(Option(*entry))
        return options

    def get_template(self, value, default=""):
        for option in self.get_options():
            if option.value == value and option.template:
                return option.template
        return default

    def formfield(self, **kwargs):
        options = self.get_options()
        minimum = 1 if self.include_blank else 2
        if len(options) < minimum:
            return forms.CharField(required=False, widget=forms.HiddenInput)

        choices = [(option.value, option.label) for option in options]
        if self.include_blank:
            choices.insert(0, ("", "---------"))
        return forms.ChoiceField(
            choices=choices,
            required=False,
            label=capfirst(self.verbose_name),
            help_text=self.help_text,
            initial=self.get_default() or choices[0][0],
        )

    def contribute_to_class(self, cls, name, **kwargs):
        super().contribute_to_class(cls, name, **kwargs)
        field = self

        def get_template(instance, default=""):
            return field.get_template(getattr(instance, name), default=default)

        setattr(cls, f"get_{name}_template", get_template)


class SizeSetSelect(forms.Select):
    """
    A select of the size sets, or a hidden input while there are none.

    The size sets are looked up when the widget is first used, not when it is
    created: some of them are in the database, and form classes are built
    while Django starts. A form copies its fields, so every form looks them up
    once.
    """

    def __init__(self, attrs=None):
        self._size_sets = None
        super().__init__(attrs)

    def __deepcopy__(self, memo):
        obj = copy.copy(self)
        obj.attrs = self.attrs.copy()
        obj._size_sets = None
        memo[id(self)] = obj
        return obj

    def get_size_sets(self):
        if self._size_sets is None:
            self._size_sets = get_size_set_choices()
        return self._size_sets

    @property
    def choices(self):
        return [("", "---------"), *self.get_size_sets()]

    @choices.setter
    def choices(self, value):
        # The choices are the size sets, whatever a form assigns.
        pass

    @property
    def is_hidden(self):
        return not self.get_size_sets()

    def render(self, name, value, attrs=None, renderer=None):
        if self.is_hidden:
            return forms.HiddenInput().render(name, value, attrs, renderer)
        return super().render(name, value, attrs, renderer)


class SizeSetFormField(forms.CharField):
    """The form field of a ``SizeSetField``."""

    widget = SizeSetSelect

    @property
    def choices(self):
        return self.widget.choices

    def validate(self, value):
        super().validate(value)
        names = [name for name, _label in self.widget.get_size_sets()]
        # Without size sets the field is hidden and hands back what it got.
        if value and names and value not in names:
            raise ValidationError(
                _("Select a valid choice. %(value)s is not one of the available choices."),
                code="invalid_choice",
                params={"value": value},
            )


class SizeSetField(models.CharField):
    """
    The name of a size set: an entry of ``MILTON_SIZE_SETS``, or one that was
    added in the admin.

    In forms it renders as a select of the size sets, or as a hidden input
    while there are none.
    """

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("verbose_name", _("Size set"))
        kwargs.setdefault("max_length", 100)
        kwargs.setdefault("blank", True)
        kwargs.setdefault("default", "")
        kwargs.setdefault(
            "help_text",
            _("Crop and sizes for this image. Leave empty to use the image as uploaded."),
        )
        super().__init__(*args, **kwargs)

    def formfield(self, **kwargs):
        return SizeSetFormField(
            required=False,
            label=capfirst(self.verbose_name),
            help_text=self.help_text,
        )
