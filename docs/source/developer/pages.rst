Content on pages that are views
===============================

Not every page of a site is a CMS page. A list of articles, a search page or
a contact form is a Django view with its own template, and editors still want
to put plugins on it: an introduction above the list, a teaser below it.

``milton.models.PageContentModel`` holds placeholders for such a page. There
is one object per page name and language, and editors fill its placeholders on
the page itself, with the CMS toolbar, as they do on a CMS page.

.. contents:: On this page
   :local:
   :depth: 1


In a view
---------

The view asks for its page content by a name of its choice and passes it to
the template:

.. code-block:: python

   from django.shortcuts import render

   from milton.pages import get_page_content


   def article_list(request):
       page_content = get_page_content(request, "articles", "articles:list")
       return render(request, "articles/list.html", {"page_content": page_content})

``get_page_content(request, page_name, view_url_name="")`` returns the object
for the current language, makes it when it is first asked for, and tells the
CMS toolbar that this is the object the page edits. The third argument is the
URL name of the view itself; see :ref:`pages-editing`.

The template renders the placeholders with django CMS's own tag:

.. code-block:: django

   {% load cms_tags %}

   {% render_placeholder page_content.header_content %}
   <h1>Articles</h1>
   …
   {% render_placeholder page_content.additional_content %}

The template needs what every page with the toolbar needs: ``{% cms_toolbar %}``
and the sekizai blocks ``css`` and ``js``.


Slots
-----

A page content has the placeholder slots of ``MILTON_PAGE_CONTENT_SLOTS``,
by default ``header_content`` and ``additional_content``. Those two are
attributes of the object. Any other slot is read with ``get_placeholder``:

.. code-block:: python

   MILTON_PAGE_CONTENT_SLOTS = ("header_content", "additional_content", "sidebar")

.. code-block:: python

   context["sidebar"] = page_content.get_placeholder("sidebar")

A placeholder is created when it is first asked for. The names the structure
board shows for the slots come from django CMS's ``CMS_PLACEHOLDER_CONF``:

.. code-block:: python

   CMS_PLACEHOLDER_CONF = {
       "header_content": {"name": _("Header content")},
       "additional_content": {"name": _("Additional content")},
   }


.. _pages-editing:

Editing
-------

Milton registers the model with the CMS toolbar in ``milton/cms_config.py``,
so a page that called ``get_page_content`` has the toolbar's edit button.
What an editor then sees depends on ``view_url_name``:

* With the URL name of the view, django CMS shows the view itself in edit
  mode, and the editor adds plugins where they will appear. The URL must
  reverse without arguments.
* Without one, or with a name that does not reverse, the placeholders are
  shown on a bare page, ``milton/pages/page_content.html``. Override that
  template to use the project's own base template.

Editing needs the model's change permission, ``milton.change_pagecontentmodel``.
Page contents are also listed in the Django admin under "Page contents",
where the URL name can be changed.
