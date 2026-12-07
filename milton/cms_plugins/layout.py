from dataclasses import replace

from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from ..conf import settings
from ..responsive import ALIGNMENT, DISTRIBUTION, GAPS
from .base import ADVANCED_FIELDSET, ATTRIBUTES_FIELDSET, MiltonPluginBase


def limit_numbers(rule_settings, limits):
    """``rule_settings`` with ``{name: (minimum, maximum)}`` for number settings."""
    return [
        replace(setting, minimum=limits[setting.name][0], maximum=limits[setting.name][1])
        if setting.name in limits
        else setting
        for setting in rule_settings
    ]


@plugin_pool.register_plugin
class SectionPlugin(MiltonPluginBase):
    model = models.Section
    name = _("Section")
    module = _("Layout")
    allow_children = True
    block_class = "section"
    default_template = "milton/plugins/section.html"

    fieldsets = [
        (None, {"fields": ("label", "section_type", "theme", "padding", "hidden")}),
        ADVANCED_FIELDSET,
    ]

    def get_render_template(self, context, instance, placeholder):
        return instance.get_section_type_template(default=self.default_template)

    def get_modifiers(self, instance):
        modifiers = []
        if instance.section_type and instance.section_type != "default":
            modifiers.append(f"type-{instance.section_type}")
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        if instance.padding:
            modifiers.append(f"padding-{instance.padding}")
        return modifiers


@plugin_pool.register_plugin
class RowPlugin(MiltonPluginBase):
    model = models.Row
    name = _("Row")
    module = _("Layout")
    render_template = "milton/plugins/row.html"
    allow_children = True
    block_class = "row"
    responsive_fields = ("columns", "gap", "justify", "align", "reverse")

    fieldsets = [
        (None, {"fields": ("label", "theme", "columns", "gap")}),
        (_("Alignment"), {"fields": ("justify", "align")}),
        (_("Behaviour"), {"fields": ("reverse", "keep_columns_on_mobile")}),
        ADVANCED_FIELDSET,
    ]

    def get_modifiers(self, instance):
        modifiers = []
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        if instance.columns:
            modifiers.append(f"columns-{instance.columns}")
        if instance.gap:
            modifiers.append(f"gap-{instance.gap}")
        if instance.justify:
            modifiers.append(f"justify-{instance.justify}")
        if instance.align:
            modifiers.append(f"align-{instance.align}")
        if instance.reverse:
            modifiers.append("reverse")
        # A row with its own column rules is not stacked by milton's CSS as well.
        if instance.keep_columns_on_mobile or instance.has_responsive_rule("columns"):
            modifiers.append("keep-columns")
        return modifiers

    def get_rule_settings(self):
        columns = settings.MILTON_GRID_COLUMNS
        return limit_numbers(super().get_rule_settings(), {"columns": (1, columns)})

    def get_rule_styles(self, name, value):
        if name == "columns" and value:
            columns = f"repeat({int(value)}, minmax(0, 1fr))"
            return {"": f"grid-auto-flow: row; grid-template-columns: {columns}"}
        if name == "gap" and value in GAPS:
            return {"": f"gap: {GAPS[value]}"}
        if name == "justify" and value in ALIGNMENT:
            return {"": f"justify-items: {ALIGNMENT[value]}"}
        if name == "align" and value in ALIGNMENT:
            return {"": f"align-items: {ALIGNMENT[value]}"}
        if name == "reverse":
            # As in milton's CSS: a grid has no reverse order, so the inline
            # direction is flipped for the row and restored for its children.
            return (
                {"": "direction: rtl", " > *": "direction: ltr"}
                if value
                else {"": "direction: ltr"}
            )
        return {}


@plugin_pool.register_plugin
class ColumnPlugin(MiltonPluginBase):
    model = models.Column
    name = _("Column")
    module = _("Layout")
    render_template = "milton/plugins/column.html"
    allow_children = True
    parent_classes = ["RowPlugin"]
    block_class = "column"
    responsive_fields = ("span", "offset", "justify", "align")

    fieldsets = [
        (None, {"fields": ("label", "theme", "span", "offset")}),
        (_("Alignment"), {"fields": ("justify", "align")}),
        ADVANCED_FIELDSET,
    ]

    def get_modifiers(self, instance):
        modifiers = []
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        if instance.span:
            modifiers.append(f"span-{instance.span}")
        if instance.offset:
            modifiers.append(f"offset-{instance.offset}")
        if instance.justify:
            modifiers.append(f"justify-{instance.justify}")
        if instance.align:
            modifiers.append(f"align-{instance.align}")
        return modifiers

    def get_rule_settings(self):
        columns = settings.MILTON_GRID_COLUMNS
        return limit_numbers(
            super().get_rule_settings(), {"span": (1, columns), "offset": (0, columns - 1)}
        )

    def get_rule_styles(self, name, value):
        if name == "span" and value:
            return {"": f"grid-column-end: span {int(value)}"}
        if name == "offset":
            return {"": f"grid-column-start: {int(value) + 1 if value else 'auto'}"}
        if name == "justify" and value in DISTRIBUTION:
            return {"": f"justify-content: {DISTRIBUTION[value]}"}
        if name == "align" and value in ALIGNMENT:
            return {"": f"align-items: {ALIGNMENT[value]}"}
        return {}


@plugin_pool.register_plugin
class FlexPlugin(MiltonPluginBase):
    model = models.Flex
    name = _("Flex layout")
    module = _("Layout")
    render_template = "milton/plugins/flex.html"
    allow_children = True
    block_class = "flex"
    responsive_fields = ("direction", "gap", "justify", "align", "wrap")

    fieldsets = [
        (None, {"fields": ("label", "direction", "gap", "wrap", "width")}),
        (_("Alignment"), {"fields": ("justify", "align")}),
        ADVANCED_FIELDSET,
    ]

    def get_modifiers(self, instance):
        modifiers = []
        if instance.direction != models.Flex.Direction.ROW:
            modifiers.append(instance.direction)
        if instance.gap:
            modifiers.append(f"gap-{instance.gap}")
        if instance.justify:
            modifiers.append(f"justify-{instance.justify}")
        if instance.align:
            modifiers.append(f"align-{instance.align}")
        if instance.wrap:
            modifiers.append("wrap")
        if instance.width == models.Flex.Width.FIT:
            modifiers.append("fit")
        return modifiers

    def get_rule_styles(self, name, value):
        if name == "direction" and value in models.Flex.Direction.values:
            return {"": f"flex-direction: {value}"}
        if name == "wrap":
            return {"": f"flex-wrap: {'wrap' if value else 'nowrap'}"}
        if name == "gap" and value in GAPS:
            return {"": f"gap: {GAPS[value]}"}
        if name == "justify" and value in DISTRIBUTION:
            return {"": f"justify-content: {DISTRIBUTION[value]}"}
        if name == "align" and value in ALIGNMENT:
            return {"": f"align-items: {ALIGNMENT[value]}"}
        return {}


@plugin_pool.register_plugin
class DividerPlugin(MiltonPluginBase):
    model = models.Divider
    name = _("Divider")
    module = _("Layout")
    render_template = "milton/plugins/divider.html"
    block_class = "divider"

    fieldsets = [
        (None, {"fields": ("label",)}),
        ATTRIBUTES_FIELDSET,
    ]
