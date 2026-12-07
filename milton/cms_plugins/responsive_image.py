from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from .base import ATTRIBUTES_FIELDSET, LINK_FIELDSET, MiltonPluginBase


@plugin_pool.register_plugin
class ResponsiveImagePlugin(MiltonPluginBase):
    model = models.ResponsiveImage
    name = _("Responsive image")
    module = _("Content")
    block_class = "responsive-image"
    default_template = "milton/plugins/responsive_image.html"
    allow_children = True
    child_classes = ["ResponsiveImageOverlayPlugin"]

    fieldsets = [
        (None, {"fields": ("image", "size_set", "alt_text", "caption")}),
        LINK_FIELDSET,
        (
            _("Advanced settings"),
            {
                "classes": ("collapse",),
                "fields": ("label", "responsive_image_type", "loading", "attributes"),
            },
        ),
    ]

    def get_render_template(self, context, instance, placeholder):
        return instance.get_responsive_image_type_template(default=self.default_template)

    def get_modifiers(self, instance):
        if instance.responsive_image_type and instance.responsive_image_type != "default":
            return [f"type-{instance.responsive_image_type}"]
        return []

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        context.update(
            {
                "alt_text": instance.get_alt_text(),
                "caption": instance.get_caption(),
                "link_url": instance.get_link_url(),
            }
        )
        return context


@plugin_pool.register_plugin
class ResponsiveImageOverlayPlugin(MiltonPluginBase):
    model = models.ResponsiveImageOverlay
    name = _("Responsive image overlay")
    module = _("Content")
    render_template = "milton/plugins/responsive_image_overlay.html"
    allow_children = True
    parent_classes = ["ResponsiveImagePlugin"]
    block_class = "responsive-image-overlay"
    responsive_fields = ("placement",)

    fieldsets = [
        (None, {"fields": ("label", "placement", "theme")}),
        ATTRIBUTES_FIELDSET,
    ]

    def get_modifiers(self, instance):
        modifiers = [instance.placement or models.ResponsiveImageOverlay.Placement.CENTER]
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        return modifiers

    def get_rule_modifier(self, name, value):
        # As above, a position is a modifier by itself.
        if name == "placement":
            return value
        return super().get_rule_modifier(name, value)

    def get_rule_styles(self, name, value):
        if name == "placement" and value in models.ResponsiveImageOverlay.Placement.values:
            vertical, _dash, horizontal = value.partition("-")
            align = {"top": "start", "center": "center", "bottom": "end"}[vertical]
            return {"": f"align-content: {align}; justify-content: {horizontal or 'center'}"}
        return {}
