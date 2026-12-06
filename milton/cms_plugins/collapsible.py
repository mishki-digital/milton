from cms.models.pluginmodel import CMSPlugin
from cms.plugin_base import CMSPluginBase
from cms.plugin_pool import plugin_pool
from django.utils.translation import gettext_lazy as _

from .. import models
from .base import MiltonPluginBase

TRIGGER_PLUGIN = "MiltonCollapsibleTriggerPlugin"


@plugin_pool.register_plugin
class MiltonCollapsiblePlugin(MiltonPluginBase):
    model = models.Collapsible
    name = _("Collapsible")
    module = _("Content")
    render_template = "milton/plugins/collapsible.html"
    allow_children = True
    block_class = "milton-collapsible"

    fieldsets = [
        (None, {"fields": ("label", "trigger_text", "is_open")}),
        (
            _("Advanced settings"),
            {"classes": ("collapse",), "fields": ("group", "anchor", "attributes")},
        ),
    ]

    def get_extra_attrs(self, context, instance):
        return {
            "id": instance.anchor,
            "group": instance.group,
            "open": instance.is_open,
        }

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        children = instance.child_plugin_instances or []
        context.update(
            {
                "trigger_plugins": [c for c in children if c.plugin_type == TRIGGER_PLUGIN],
                "content_plugins": [c for c in children if c.plugin_type != TRIGGER_PLUGIN],
            }
        )
        return context


@plugin_pool.register_plugin
class MiltonCollapsibleTriggerPlugin(CMSPluginBase):
    """Holds the plugins that form a collapsible's trigger. It has no settings."""

    model = CMSPlugin
    name = _("Collapsible trigger")
    module = _("Content")
    render_template = "milton/plugins/collapsible_trigger.html"
    allow_children = True
    parent_classes = ["MiltonCollapsiblePlugin"]
    show_add_form = False
    # django CMS 5.1+: a structural container, not opened for editing.
    is_slot = True
