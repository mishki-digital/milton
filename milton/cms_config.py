from cms.app_base import CMSAppConfig

from .models import PageContentModel
from .pages import render_page_content


class MiltonCMSConfig(CMSAppConfig):
    cms_enabled = True
    # Lets editors fill a PageContentModel's placeholders on the page itself.
    cms_toolbar_enabled_models = [(PageContentModel, render_page_content)]
