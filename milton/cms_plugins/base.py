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

    ``responsive_fields`` names the model fields an editor may set again for
    each breakpoint (see ``milton.responsive``). Every plugin can also be
    hidden per breakpoint. ``get_rule_styles`` says what such a rule does in
    CSS, which milton needs for breakpoints that editors added.
    """

    block_class = ""
    responsive_fields = ()
    #: Another title for the section a plugin without ``responsive_fields``
    #: has for its visibility rule, instead of "Responsive rules".
    responsive_title = None

    def get_form(self, request, obj=None, **kwargs):
        kwargs["form"] = responsive.build_form(self.form, self.model, self.responsive_fields)
        return super().get_form(request, obj, **kwargs)

    def get_fieldsets(self, request, obj=None):
        return [
            *super().get_fieldsets(request, obj),
            *responsive.build_fieldsets(
                obj, self.responsive_fields, request.POST, self.responsive_title
            ),
        ]

    def get_modifiers(self, instance):
        """Modifier names; ``"gap-md"`` becomes ``<block_class>--gap-md``."""
        return []

    def get_rule_modifier(self, name, value):
        """The modifier a responsive rule stands for, as in ``get_modifiers``."""
        return responsive.rule_modifier(name, value)

    def get_rule_classes(self, instance):
        """
        The classes of the plugin's responsive rules, widest breakpoint first:
        ``<block_class>--<breakpoint>-<modifier>``, and ``milton-hidden--`` or
        ``milton-only--<breakpoint>`` for visibility.
        """
        classes = []
        for breakpoint, values in instance.get_responsive_rules():
            for name in self.responsive_fields:
                if name in values:
                    modifier = slugify(self.get_rule_modifier(name, values[name]))
                    classes.append(f"{self.block_class}--{breakpoint.name}-{modifier}")
            if values.get(responsive.VISIBILITY) in (responsive.HIDDEN, responsive.ONLY):
                classes.append(f"milton-{values[responsive.VISIBILITY]}--{breakpoint.name}")
        return classes

    def get_rule_styles(self, name, value):
        """
        What a responsive rule does, as CSS declarations by selector suffix:
        ``{"": "gap: 0"}`` for the plugin's own element, ``{" > *": ...}``
        for its children.

        Milton writes this into the page for rules on breakpoints that
        editors added, because the project's CSS has no media query for
        those. A rule without an answer here is a class and nothing more on
        such a breakpoint. The visibility rule needs none.

        Only return CSS made from values this method knows: it is written
        into the page as it is.
        """
        return {}

    def get_generated_styles(self, instance):
        """
        ``(scope, css)`` for the rules on breakpoints that editors added: a
        class for the root element and the CSS written for it. Both are empty
        for a plugin without such rules.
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
                f"{self.block_class}--{slugify(modifier)}"
                for modifier in self.get_modifiers(instance)
            ),
            *self.get_rule_classes(instance),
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
