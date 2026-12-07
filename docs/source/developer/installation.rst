Installation
============

Requirements
------------

* Python 3.10 or later
* Django 5.2 or later
* django CMS 5.0 or 5.1
* django-filer, easy-thumbnails, djangocms-link and
  djangocms-attributes-field, which are installed with milton

Milton does not depend on a text plugin. Cards, heroes, slides and responsive image
overlays take their content from child plugins, so a project will usually
install one, such as djangocms-text.


Install the package
-------------------

Milton is not on PyPI yet. It is installed from its git repository, pinned to
the tag of a version. The current version is 0.3.0, tagged ``v0.3.0``.

In a ``requirements.txt``:

.. code-block:: text

   milton @ git+https://github.com/mishki-digital/milton.git@v0.3.0

In the ``pyproject.toml`` of a project managed with uv:

.. code-block:: toml

   [project]
   dependencies = [
       "milton==0.3.0",
   ]

   [tool.uv.sources]
   milton = { git = "https://github.com/mishki-digital/milton.git", tag = "v0.3.0" }

The command
``uv add git+https://github.com/mishki-digital/milton.git --tag v0.3.0``
writes the same entry under ``[tool.uv.sources]``.

Over SSH the address is
``git+ssh://git@github.com/mishki-digital/milton.git@v0.3.0`` in a
``requirements.txt`` and
``git = "ssh://git@github.com/mishki-digital/milton.git"`` for uv.

The tag is what pins the version: pip and uv install what the tag points at
and do not compare it with a version number. In the uv example,
``milton==0.3.0`` states the version for the reader, and applies once milton
is installed from a package index. To pin a single commit instead, put its
hash in place of the tag in a ``requirements.txt``, and write
``rev = "<hash>"`` in place of ``tag`` for uv.

To upgrade, change the version in these lines to that of a newer tag.

Add milton and the apps it builds on to ``INSTALLED_APPS``:

.. code-block:: python

   INSTALLED_APPS = [
       # ...
       "cms",
       "menus",
       "treebeard",
       "sekizai",
       "filer",
       "easy_thumbnails",
       "djangocms_link",
       "djangocms_attributes_field",
       "milton",
   ]

Create milton's tables:

.. code-block:: console

   python manage.py migrate milton

Then run Django's checks. Milton reports malformed settings there, see
:ref:`settings-checks`:

.. code-block:: console

   python manage.py check


Templates
---------

Milton's plugin templates add its stylesheet and script to the sekizai blocks
``css`` and ``js``, and milton adds the CSS of the responsive rules to
``css``. A base template needs both, as django CMS itself requires:

.. code-block:: django

   {% load cms_tags sekizai_tags %}
   <head>
     {% render_block "css" %}
     {# The project's own CSS comes after milton's. #}
     <link rel="stylesheet" href="{% static 'site/site.css' %}">
   </head>
   <body>
     {% cms_toolbar %}
     {% placeholder "content" %}
     {% render_block "js" %}
   </body>

The stylesheet is only added to pages that contain a milton plugin, and the
script only to pages with a collapsible or a slider. To bundle both into the
project's own assets instead, see :ref:`styling-bundling`.


Thumbnails
----------

Milton crops images with easy-thumbnails. To crop around the subject location
an editor sets on a filer image, use filer's thumbnail processor:

.. code-block:: python

   THUMBNAIL_PROCESSORS = (
       "easy_thumbnails.processors.colorspace",
       "easy_thumbnails.processors.autocrop",
       "filer.thumbnail_processors.scale_and_crop_with_subject_location",
       "easy_thumbnails.processors.filters",
   )

Without it, images are cropped around their centre.


What to do next
---------------

A fresh installation works, and looks like nothing: rows divide into
columns, responsive images scale, and no element has a colour or spacing of its own.
Two things make it a site:

1. Configure what editors can choose in :doc:`settings`: themes, template
   variants, breakpoints and image size sets. Breakpoints and size sets are the
   two things editors can add to themselves, in the admin.
2. Write the project's CSS for milton's classes and custom properties, see
   :doc:`styling`. The responsive rules editors set need none: milton writes
   their CSS into the page, see :doc:`responsive`. For the project's own
   styles, ``manage.py milton_scss`` writes the breakpoints as an SCSS
   module.


Limiting where plugins can be used
----------------------------------

Plugin class names are plain, such as ``RowPlugin``, and the plugins that
only make sense inside another one are already restricted:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Plugin
     - Can only be added to
   * - ``ColumnPlugin``
     - ``RowPlugin``
   * - ``ResponsiveImageOverlayPlugin``
     - ``ResponsiveImagePlugin``
   * - ``SlidePlugin``
     - ``SliderPlugin``
   * - ``CollapsibleTriggerPlugin``
     - ``CollapsiblePlugin``

A responsive image only accepts overlays as children, and a slider only slides. Every
other milton plugin accepts any child plugin. Restrict them per placeholder
with django CMS's ``CMS_PLACEHOLDER_CONF``:

.. code-block:: python

   CMS_PLACEHOLDER_CONF = {
       "content": {
           "plugins": ["SectionPlugin"],
           "child_classes": {
               "SectionPlugin": ["RowPlugin", "FlexPlugin", "TextPlugin"],
           },
       },
   }
