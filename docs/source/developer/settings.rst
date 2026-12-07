Settings
========

All of milton's settings are optional, and changing any of them never needs a
migration: the choices they define are read when a form is built, not stored
in the database schema.

.. contents:: On this page
   :local:
   :depth: 1


Overview
--------

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - Setting
     - Default
   * - :ref:`MILTON_GRID_COLUMNS <setting-grid-columns>`
     - ``12``
   * - :ref:`MILTON_TAG_CHOICES <setting-tag-choices>`
     - ``("div", "section", "article", "header", "footer", "aside")``
   * - :ref:`MILTON_SECTION_TYPES <setting-types>`, ``MILTON_RESPONSIVE_IMAGE_TYPES``,
       ``MILTON_HERO_TYPES``, ``MILTON_CARD_TYPES``
     - One entry, ``"default"``, with milton's own template
   * - :ref:`MILTON_SECTION_THEMES <setting-themes>`, ``MILTON_ROW_THEMES``,
       ``MILTON_COLUMN_THEMES``, ``MILTON_HERO_THEMES``,
       ``MILTON_CARD_THEMES``, ``MILTON_SLIDE_THEMES``,
       ``MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES``
     - ``()``: no theme field
   * - :ref:`MILTON_BREAKPOINTS <setting-breakpoints>`
     - ``{"sm": 480, "md": 768, "lg": 1024, "xl": 1440}``
   * - :ref:`MILTON_SIZE_SETS <setting-size-sets>`
     - ``{}``: only the size sets from the admin
   * - :ref:`MILTON_SLIDER_DEFAULTS <setting-slider-defaults>`
     - One slide per view, sliding, with navigation buttons
   * - :ref:`MILTON_PAGE_CONTENT_SLOTS <setting-page-content-slots>`
     - ``("header_content", "additional_content")``


Layout
------

.. _setting-grid-columns:

``MILTON_GRID_COLUMNS``
   The number of tracks in the layout grid: the highest number of columns an
   editor can give a row, and the widest a column can be. Default: ``12``.

   The shipped stylesheet has classes for up to 12. For a larger grid,
   compile milton's SCSS with a matching ``$grid-columns``, see
   :ref:`styling-compiling`.

.. _setting-tag-choices:

``MILTON_TAG_CHOICES``
   The HTML tags an editor may choose for a section, row, column or flex
   layout. The first one is the default.

   .. code-block:: python

      MILTON_TAG_CHOICES = ("div", "section", "article", "header", "footer", "aside")


.. _setting-types:

Template variants
-----------------

``MILTON_SECTION_TYPES``, ``MILTON_RESPONSIVE_IMAGE_TYPES``, ``MILTON_HERO_TYPES``, ``MILTON_CARD_TYPES``
   Each is a list of ``(value, label, template)``. The plugin renders with
   the template of the type an editor picked.

   .. code-block:: python

      from django.utils.translation import gettext_lazy as _

      MILTON_SECTION_TYPES = [
          ("default", _("Default"), "milton/plugins/section.html"),
          ("narrow", _("Narrow"), "site/plugins/section_narrow.html"),
      ]

   * The "Type" field is hidden in the plugin form while a list has fewer
     than two entries.
   * A type other than ``"default"`` also adds a class,
     ``section-type-narrow``, so a variant that only differs in
     looks can reuse milton's template.
   * A plugin whose stored type is no longer in the list falls back to
     milton's own template.

   See :ref:`extending-templates` for what a template receives.


.. _setting-themes:

Themes
------

``MILTON_SECTION_THEMES``, ``MILTON_ROW_THEMES``, ``MILTON_COLUMN_THEMES``, ``MILTON_HERO_THEMES``, ``MILTON_CARD_THEMES``, ``MILTON_SLIDE_THEMES``, ``MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES``
   Each is a list of ``(value, label)``, or of bare strings, which get a
   label made from the value (``"deep_blue"`` becomes "Deep Blue").

   .. code-block:: python

      MILTON_SECTION_THEMES = [("light", _("Light")), ("dark", _("Dark"))]
      MILTON_CARD_THEMES = ["outlined", "filled"]

   A theme is a hook, and nothing more: milton renders the class
   ``section-theme-dark`` and the project styles it.

   **A plugin's form only has a "Theme" field while its list is not empty.**
   Every list is empty by default, so a fresh installation has no theme
   fields at all. The theme is always optional for the editor.


.. _setting-breakpoints:

Breakpoints
-----------

``MILTON_BREAKPOINTS``
   The site's own breakpoints: named screen widths in pixels. Each name
   stands for "screens up to this width". ``manage.py milton_scss`` writes
   them as an SCSS module for the project's own styles, see
   :ref:`responsive-scss`.

   .. code-block:: python

      MILTON_BREAKPOINTS = {"sm": 480, "md": 768, "lg": 1024, "xl": 1440}

   Milton keeps them as rows of ``milton.models.Breakpoint``, where editors
   can add breakpoints of their own, and syncs the rows with this setting.
   :ref:`responsive-breakpoints` explains the sync. All breakpoints, the
   site's and the editors', are used in two places:

   * They are the choices in the :doc:`responsive rules <responsive>` of
     every plugin, a slider's included. Milton writes the CSS of the rules
     into the page, so the project's CSS needs nothing for them.
   * They are the choices for the sizes of a size set that is added in the
     admin.

   The widths in the setting are also the ``srcset`` candidates of
   :doc:`images <images>` whose size set lists no sizes of its own.

   Names must be lowercase letters and digits and start with a letter.
   Editors see them in the forms, and plugins store their rules under them.

   .. list-table::
      :header-rows: 1
      :widths: 36 64

      * - Change to the setting
        - What the sync does
      * - A new name
        - Adds a row. If editors have a breakpoint of that name already,
          it becomes the site's and takes the width from the setting.
      * - Another width for a name
        - Writes the width to the same row. Rules and sizes for the
          breakpoint follow. Run ``milton_scss`` again for the project's
          SCSS.
      * - A name is removed
        - Keeps the row and hands it to the editors, who can then change
          or delete it. Nothing that was set for it is lost.
      * - A name is renamed
        - Is a removed name and a new one: what was set for the old name
          stays with the old name.


.. _setting-size-sets:

Images
------

``MILTON_SIZE_SETS``
   Named crops and sizes for images: the site's own size sets. Responsive images,
   cards, heroes and sliders offer them in a "Size set" field, together
   with those editors add in the admin (see
   :ref:`images-admin-size-sets`). The field is hidden while there are
   neither.

   .. code-block:: python

      MILTON_SIZE_SETS = {
          "teaser": {
              "label": _("Teaser"),
              "width": 800,          # the widest the image is shown, in px
              "aspect_ratio": 1.5,   # width / height
              "sizes": [             # optional: what differs on some screens
                  {"max_width": 480, "width": 440},
                  {"max_width": 1024, "width": 640, "aspect_ratio": 1},
              ],
          },
      }

   ``width``, ``height`` and ``aspect_ratio`` can be combined freely, on the
   size set and on each of its ``sizes``; whatever is missing follows the
   image itself. Every entry of ``sizes`` needs a ``max_width``, a
   ``min_width`` or both: it applies on screens up to the one, from the
   other, or between the two. ``label`` defaults to the name in title case.

   :doc:`images` explains what is rendered from a size set.

   Size sets and :ref:`breakpoints <setting-breakpoints>` are the two
   settings that editors can add to. Everything else is decided in the
   settings alone: a theme or a template variant needs CSS or a template to
   mean anything, so an entry made in the admin would do nothing.


.. _setting-slider-defaults:

Slider
------

``MILTON_SLIDER_DEFAULTS``
   What a slider does where an editor leaves a field empty. Give any subset
   of the keys; the rest keep milton's defaults.

   .. code-block:: python

      MILTON_SLIDER_DEFAULTS = {
          "slides_per_view": "1",   # "auto" or "1" to "6"
          "space_between": 0,       # px
          "speed": 300,             # ms
          "effect": "slide",        # or "fade"
          "centered_slides": False,
          "autoplay": False,
          "navigation": True,
      }

   The slider form shows the current default in each of these fields, as
   "Default (3)" in a select or as a placeholder in a number field. A project
   therefore sets its usual slider once, and editors only record exceptions.
   Changing the setting later changes every slider that left the field empty.


.. _setting-page-content-slots:

Page content
------------

``MILTON_PAGE_CONTENT_SLOTS``
   The placeholder slots of a ``PageContentModel``, which holds plugins for
   a page that is a Django view: see :doc:`pages`.

   .. code-block:: python

      MILTON_PAGE_CONTENT_SLOTS = ("header_content", "additional_content")

   A slot that is removed from the setting keeps its placeholder and its
   plugins in the database; it is only no longer shown.


.. _settings-checks:

System checks
-------------

``python manage.py check`` reports malformed settings:

.. list-table::
   :header-rows: 1
   :widths: 18 82

   * - ID
     - Meaning
   * - ``milton.E001``
     - ``MILTON_GRID_COLUMNS`` is not a positive integer.
   * - ``milton.W001``
     - ``MILTON_GRID_COLUMNS`` is larger than 12, the highest count the
       shipped stylesheet has classes for.
   * - ``milton.E002``
     - ``MILTON_TAG_CHOICES`` is empty.
   * - ``milton.E003``
     - An entry of a ``MILTON_*_TYPES`` setting is not a
       ``(value, label, template)`` tuple.
   * - ``milton.E004``
     - ``MILTON_SIZE_SETS``, or one of its entries, is not a dict.
   * - ``milton.E005``
     - A size in ``MILTON_SIZE_SETS`` has neither a ``max_width`` nor a
       ``min_width``.
   * - ``milton.E006``
     - An entry of a ``MILTON_*_THEMES`` setting is neither a
       ``(value, label)`` tuple nor a string.
   * - ``milton.E007``
     - ``MILTON_SLIDER_DEFAULTS`` is not a dict, or has an unknown key.
   * - ``milton.E008``
     - ``MILTON_BREAKPOINTS`` is not a dict, or has a name or a width that
       is not allowed.
   * - ``milton.E009``
     - ``MILTON_PAGE_CONTENT_SLOTS`` is not a list of slot names.


Reading settings in code
------------------------

Read a setting through ``milton.conf.settings``, so that a setting the
project has not set falls back to milton's default:

.. code-block:: python

   from milton.breakpoints import get_breakpoints, get_site_breakpoints
   from milton.conf import settings

   settings.MILTON_GRID_COLUMNS       # 12, unless the project says otherwise
   get_site_breakpoints()             # those of MILTON_BREAKPOINTS, narrowest first
   get_breakpoints()                  # all of them, from the database

Values are looked up on every access, so ``override_settings`` and
pytest-django's ``settings`` fixture work in tests.
