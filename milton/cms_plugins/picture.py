from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from .base import ATTRIBUTES_FIELDSET, LINK_FIELDSET, MiltonPluginBase


@plugin_pool.register_plugin
class MiltonPicturePlugin(MiltonPluginBase):
    model = models.Picture
    name = _("Picture")
    module = _("Content")
    block_class = "milton-picture"
    default_template = "milton/plugins/picture.html"
    allow_children = True
    child_classes = ["MiltonPictureOverlayPlugin"]

    fieldsets = [
        (None, {"fields": ("image", "size_set", "alt_text", "caption")}),
        LINK_FIELDSET,
        (
            _("Advanced settings"),
            {
                "classes": ("collapse",),
                "fields": ("label", "picture_type", "loading", "attributes"),
            },
        ),
    ]

    def get_render_template(self, context, instance, placeholder):
        return instance.get_picture_type_template(default=self.default_template)

    def get_modifiers(self, instance):
        if instance.picture_type and instance.picture_type != "default":
            return [f"type-{instance.picture_type}"]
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
class MiltonPictureOverlayPlugin(MiltonPluginBase):
    model = models.PictureOverlay
    name = _("Picture overlay")
    module = _("Content")
    render_template = "milton/plugins/picture_overlay.html"
    allow_children = True
    parent_classes = ["MiltonPicturePlugin"]
    block_class = "milton-picture-overlay"
    responsive_fields = ("placement",)

    fieldsets = [
        (None, {"fields": ("label", "placement", "theme")}),
        ATTRIBUTES_FIELDSET,
    ]

    def get_modifiers(self, instance):
        modifiers = [instance.placement or models.PictureOverlay.Placement.CENTER]
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        return modifiers

    def get_rule_modifier(self, name, value):
        # As above, a position is a modifier by itself.
        if name == "placement":
            return value
        return super().get_rule_modifier(name, value)

    def get_rule_styles(self, name, value):
        if name == "placement" and value in models.PictureOverlay.Placement.values:
            vertical, _dash, horizontal = value.partition("-")
            align = {"top": "start", "center": "center", "bottom": "end"}[vertical]
            return {"": f"align-content: {align}; justify-content: {horizontal or 'center'}"}
        return {}
