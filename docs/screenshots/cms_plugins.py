from cms.plugin_base import CMSPluginBase
from cms.plugin_pool import plugin_pool

from .models import Sample


class SamplePluginBase(CMSPluginBase):
    model = Sample
    module = "Content"
    text_enabled = False


@plugin_pool.register_plugin
class SampleHeadingPlugin(SamplePluginBase):
    name = "Heading"
    render_template = "screenshots/heading.html"


@plugin_pool.register_plugin
class SampleTextPlugin(SamplePluginBase):
    name = "Text"
    render_template = "screenshots/text.html"


@plugin_pool.register_plugin
class SampleButtonPlugin(SamplePluginBase):
    name = "Button"
    render_template = "screenshots/button.html"
