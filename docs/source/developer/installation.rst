Installation
============

Requirements
------------

* Python 3.10 or later
* Django 5.2 or later
* django CMS 5.0 or 5.1
* django-filer, easy-thumbnails, djangocms-link and
  djangocms-attributes-field, which are installed with milton

Milton does not depend on a text plugin. Cards, heroes, slides and picture
overlays take their content from child plugins, so a project will usually
install one, such as djangocms-text.


Install the package
-------------------

Milton is installed from its repository:

.. code-block:: console

   pip install <path or git URL of the milton repository>

Add it and the apps it builds on to ``INSTALLED_APPS``:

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
``css`` and ``js``. A base template needs both, as django CMS itself requires:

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
columns, pictures scale, and no element has a colour or spacing of its own.
Three things make it a site:

1. Configure what editors can choose in :doc:`settings`: themes, template
   variants, breakpoints and image size sets. Breakpoints and size sets are the
   two things editors can add to themselves, in the admin.
2. Write the project's CSS for milton's classes and custom properties, see
   :doc:`styling`.
3. Write the media queries for the responsive rules editors can set, see
   :doc:`responsive`. A complete starting point ships with milton's demo
   project.


Limiting where plugins can be used
----------------------------------

All plugin class names start with ``Milton``, and the plugins that only make
sense inside another one are already restricted:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Plugin
     - Can only be added to
   * - ``MiltonColumnPlugin``
     - ``MiltonRowPlugin``
   * - ``MiltonPictureOverlayPlugin``
     - ``MiltonPicturePlugin``
   * - ``MiltonSlidePlugin``
     - ``MiltonSliderPlugin``
   * - ``MiltonCollapsibleTriggerPlugin``
     - ``MiltonCollapsiblePlugin``

A picture only accepts overlays as children, and a slider only slides. Every
other milton plugin accepts any child plugin. Restrict them per placeholder
with django CMS's ``CMS_PLACEHOLDER_CONF``:

.. code-block:: python

   CMS_PLACEHOLDER_CONF = {
       "content": {
           "plugins": ["MiltonSectionPlugin"],
           "child_classes": {
               "MiltonSectionPlugin": ["MiltonRowPlugin", "MiltonFlexPlugin", "TextPlugin"],
           },
       },
   }
