from django.shortcuts import render

from milton.pages import get_page_content


def articles(request):
    """A page that is a Django view, with placeholders from a PageContentModel."""
    page_content = get_page_content(request, "articles", "articles")
    return render(request, "articles.html", {"page_content": page_content})
