"""
Placeholders on pages that are Django views and not CMS pages.

A view asks for its ``PageContentModel`` and renders the placeholders in its
template::

    def article_list(request):
        page_content = get_page_content(request, "articles", "articles:list")
        return render(request, "articles/list.html", {"page_content": page_content})

.. code-block:: django

    {% load cms_tags %}
    {% render_placeholder page_content.header_content %}

``milton.cms_config`` registers the model with the CMS toolbar, so the page
gets the toolbar's edit button and editors add plugins on the page itself.
"""

from cms.toolbar.utils import get_toolbar_from_request
from django.shortcuts import render
from django.urls import NoReverseMatch, resolve, reverse
from django.utils.translation import get_language

FALLBACK_TEMPLATE = "milton/pages/page_content.html"


def get_page_content(request, page_name, view_url_name=""):
    """
    The ``PageContentModel`` of ``page_name`` in the current language, made
    when it is first asked for, and set as the object the CMS toolbar edits.

    ``view_url_name`` is the URL name of the calling view, which must reverse
    without arguments. With it, editors edit the content on that page.
    """
    from .models import PageContentModel

    page_content, _created = PageContentModel.objects.get_or_create(
        language_code=get_language(),
        page_name=page_name,
        defaults={"view_url_name": view_url_name},
    )
    if view_url_name and not page_content.view_url_name:
        page_content.view_url_name = view_url_name
        page_content.save(update_fields=["view_url_name"])
    get_toolbar_from_request(request).set_object(page_content)
    return page_content


def render_page_content(request, page_content):
    """
    What django CMS shows when a ``PageContentModel`` is edited or previewed:
    the view named in ``view_url_name``, or, without one, the placeholders on
    a page of their own (``milton/pages/page_content.html``).
    """
    if page_content.view_url_name:
        try:
            url = reverse(page_content.view_url_name)
        except NoReverseMatch:
            url = None
        if url:
            match = resolve(url)
            return match.func(request, *match.args, **match.kwargs)
    placeholders = [
        page_content.get_placeholder(slot) for slot in page_content.get_placeholder_slots()
    ]
    return render(
        request,
        FALLBACK_TEMPLATE,
        {"object": page_content, "placeholders": placeholders},
    )
