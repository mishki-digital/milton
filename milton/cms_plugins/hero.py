from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from .base import LINK_FIELDSET, MiltonPluginBase


@plugin_pool.register_plugin
class MiltonHeroPlugin(MiltonPluginBase):
    model = models.Hero
    name = _("Hero")
    module = _("Content")
    allow_children = True
    block_class = "milton-hero"
    responsive_fields = ("full_height",)
    default_template = "milton/plugins/hero.html"

    fieldsets = [
        (None, {"fields": ("image", "size_set", "alt_text", "full_height", "theme")}),
        (
            _("Background video"),
            {"classes": ("collapse",), "fields": ("video_url", "video_type", "video_poster")},
        ),
        LINK_FIELDSET,
        (
            _("Advanced settings"),
            {"classes": ("collapse",), "fields": ("label", "hero_type", "attributes")},
        ),
    ]

    def get_render_template(self, context, instance, placeholder):
        return instance.get_hero_type_template(default=self.default_template)

    def get_modifiers(self, instance):
        modifiers = []
        if instance.hero_type and instance.hero_type != "default":
            modifiers.append(f"type-{instance.hero_type}")
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        if instance.full_height:
            modifiers.append("full-height")
        return modifiers

    def get_rule_styles(self, name, value):
        if name == "full_height":
            if value:
                return {"": "min-height: 100vh; min-height: 100svh"}
            return {"": "min-height: var(--milton-hero-min-height, 0)"}
        return {}

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        context.update(
            {
                "alt_text": instance.get_alt_text(),
                "link_url": instance.get_link_url(),
                "poster_url": instance.video_poster.url if instance.video_poster_id else "",
            }
        )
        return context
