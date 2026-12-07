from cms.models.fields import PlaceholderRelationField
from cms.utils.placeholder import get_placeholder_from_slot
from django.db import models
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _

from ..conf import settings


class PageContentModel(models.Model):
    """
    Placeholders for a page that is a Django view and not a CMS page, such as
    a list of articles. Editors fill them with plugins on the page itself, as
    they do on a CMS page.

    There is one object per page name and language. A view gets its object
    with ``milton.pages.get_page_content`` and renders the placeholders with
    ``{% render_placeholder page_content.header_content %}``.

    The slots are those of ``MILTON_PAGE_CONTENT_SLOTS``. The two default
    slots are attributes, ``header_content`` and ``additional_content``; any
    other is read with ``get_placeholder``.
    """

    language_code = models.CharField(_("language"), max_length=15)
    page_name = models.CharField(
        _("page name"),
        max_length=255,
        help_text=_("The name the view asks for its content by."),
    )
    view_url_name = models.CharField(
        _("view URL name"),
        max_length=255,
        blank=True,
        default="",
        help_text=_(
            "The URL name of the view that shows the page, such as 'articles:list'. "
            "Editors then edit the content on that page. Without it, the content "
            "is edited on a page of its own."
        ),
    )

    placeholders = PlaceholderRelationField()

    class Meta:
        verbose_name = _("Page content")
        verbose_name_plural = _("Page contents")
        ordering = ["page_name", "language_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["language_code", "page_name"],
                name="milton_page_content_unique",
            )
        ]

    def __str__(self):
        return f"{self.page_name} ({self.language_code})"

    def get_placeholder_slots(self):
        """The slots django CMS shows in the structure board."""
        return list(settings.MILTON_PAGE_CONTENT_SLOTS)

    def get_template(self):
        # django CMS asks for a template to scan for placeholders first, and
        # uses get_placeholder_slots() when there is none.
        return None

    def get_placeholder(self, slot):
        """The placeholder of a slot, created when it is first asked for."""
        return get_placeholder_from_slot(self.placeholders, slot)

    @cached_property
    def header_content(self):
        return self.get_placeholder("header_content")

    @cached_property
    def additional_content(self):
        return self.get_placeholder("additional_content")
