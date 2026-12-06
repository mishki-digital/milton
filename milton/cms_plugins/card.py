from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from .base import LINK_FIELDSET, MiltonPluginBase


@plugin_pool.register_plugin
class MiltonCardPlugin(MiltonPluginBase):
    model = models.Card
    name = _("Card")
    module = _("Content")
    allow_children = True
    block_class = "milton-card"
    default_template = "milton/plugins/card.html"

    fieldsets = [
        (None, {"fields": ("image", "size_set", "alt_text", "caption", "date", "theme")}),
        LINK_FIELDSET,
        (
            _("Advanced settings"),
            {"classes": ("collapse",), "fields": ("label", "card_type", "attributes")},
        ),
    ]

    def get_render_template(self, context, instance, placeholder):
        return instance.get_card_type_template(default=self.default_template)

    def get_modifiers(self, instance):
        modifiers = []
        if instance.card_type and instance.card_type != "default":
            modifiers.append(f"type-{instance.card_type}")
        if instance.theme:
            modifiers.append(f"theme-{instance.theme}")
        return modifiers

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        context.update(
            {
                "alt_text": instance.get_alt_text(),
                "caption": instance.get_caption() if instance.image_id else "",
                "link_url": instance.get_link_url(),
            }
        )
        return context
