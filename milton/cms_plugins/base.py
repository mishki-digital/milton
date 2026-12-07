from cms.plugin_base import CMSPluginBase
from django.utils.safestring import mark_safe
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from sekizai.helpers import get_varname

from .. import responsive
from ..helpers import build_attrs

ADVANCED_FIELDSET = (
    _("Advanced settings"),
    {"classes": ("collapse",), "fields": ("tag_type", "attributes")},
)

ATTRIBUTES_FIELDSET = (
    _("Advanced settings"),
    {"classes": ("collapse",), "fields": ("attributes",)},
)
LINK_FIELDSET = (
    _("Link"),
    {"classes": ("collapse",), "fields": ("link", "link_target")},
)


class MiltonPluginBase(CMSPluginBase):
    """
    Base for milton's plugins.

    Each plugin names its root CSS class in ``block_class`` and returns its
    modifiers from ``get_modifiers``. The root element's attributes, merged
    with whatever the editor entered in the attributes field, reach the
    template as ``attrs``.

    ``responsive_fields`` names the model fields an editor may change in a
    responsive rule (see ``milton.responsive``); every plugin can also be
    hidden on some screens. ``get_rule_styles`` says what a value of such a
    field does in CSS, which milton writes into the page for the rules.
    """

    block_class = ""
    responsive_fields = ()

    def get_rule_settings(self):
        """
        What a responsive rule of this plugin can change, as a list of
        ``milton.responsive.RuleSetting``: the ``responsive_fields`` and the
        visibility, in the order the form offers them.
        """
        return [
            *(
                responsive.setting_for_field(self.model._meta.get_field(name))
                for name in self.responsive_fields
            ),
            responsive.VISIBILITY_SETTING,
        ]

    def get_form(self, request, obj=None, **kwargs):
        kwargs["form"] = responsive.build_form(
            self.form, self.get_rule_settings(), self.responsive_fields
        )
        return super().get_form(request, obj, **kwargs)

    def get_fieldsets(self, request, obj=None):
        return [
            *super().get_fieldsets(request, obj),
            *responsive.build_fieldsets(obj, request.POST),
        ]

    def get_modifiers(self, instance):
        """Modifier names; ``"gap-md"`` becomes ``<block_class>-gap-md``."""
        return []

    def get_rule_styles(self, name, value):
        """
        What a value of one of the ``responsive_fields`` does, as CSS
        declarations by selector suffix: ``{"": "gap: 0"}`` for the plugin's
        own element, ``{" > *": ...}`` for its children. Return the same as
        the modifier class of that value in milton's CSS does.

        Milton writes this into the page, inside the media queries of the
        plugin's rules. A value without an answer here does nothing. The
        visibility needs none.

        Only return CSS made from values this method knows: it is written
        into the page as it is.
        """
        return {}

    def get_generated_styles(self, instance):
        """
        ``(scope, css)`` for the plugin's responsive rules: a class for the
        root element and the CSS written for it. Both are empty for a plugin
        without rules.
        """
        return responsive.build_rule_styles(
            self.block_class,
            instance.get_responsive_rules(),
            self.responsive_fields,
            self.get_rule_styles,
        )

    def get_extra_attrs(self, context, instance):
        """Further attributes for the root element, as keyword arguments."""
        return {}

    def get_css_classes(self, instance):
        # Modifiers may come from settings (types, themes), so make them class-safe.
        return [
            self.block_class,
            *(
                f"{self.block_class}-{slugify(modifier)}"
                for modifier in self.get_modifiers(instance)
            ),
        ]

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        classes = self.get_css_classes(instance)
        scope, css = self.get_generated_styles(instance)
        if css:
            classes.append(scope)
            # Into the page's "css" block, like milton's stylesheet. django
            # CMS keeps it with a cached placeholder and passes it on when a
            # plugin is rendered again after an edit.
            holder = context.get(get_varname())
            if holder is not None:
                holder["css"].append(mark_safe(f"<style>{css}</style>"))  # noqa: S308
        context["attrs"] = build_attrs(
            instance.attributes,
            classes,
            **self.get_extra_attrs(context, instance),
        )
        return context
