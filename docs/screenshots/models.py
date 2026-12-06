from cms.models.pluginmodel import CMSPlugin
from django.db import models


class Sample(CMSPlugin):
    """A piece of sample text: a stand-in for a site's text plugin."""

    text = models.TextField()

    def __str__(self):
        return self.text[:40]
