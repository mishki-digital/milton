Developer documentation
=======================

This part is for developers who add milton to a django CMS project.

Start with :doc:`installation` and :doc:`settings`. :doc:`plugins` describes
what each plugin stores and renders. :doc:`responsive`, :doc:`images` and
:doc:`styling` cover how milton deals with screen sizes, images and CSS:
milton renders classes and markup, and the project gives them their look.
:doc:`pages` is about placeholders on pages that are Django views.

.. toctree::
   :maxdepth: 2
   :caption: Using milton

   installation
   settings
   plugins
   responsive
   images
   pages
   styling

.. toctree::
   :maxdepth: 2
   :caption: Building on milton

   extending
   editor_guide
   api

.. toctree::
   :maxdepth: 2
   :caption: Working on milton

   contributing
   frontend
   changelog


The idea in short
-----------------

Structure, not design
   A plugin renders semantic markup with plain classes such as ``row``. The
   shipped stylesheet makes that markup *work* (a row is a grid, an overlay
   lies over its image) and stops there. Nothing has a colour, a font or a
   fixed spacing value.

Options come from settings
   Themes, template variants, breakpoints and image sizes are lists in the
   project's settings. A plugin form only shows a field while there is
   something to choose, and changing a setting never needs a migration.

Editors set up large screens, then record exceptions
   Every plugin form ends with a list of responsive rules: for a breakpoint
   "and lower", "and above" or "only", one or more settings get another
   value. Milton writes the CSS of the rules into the page, for the site's
   breakpoints and for those editors add, so the project's CSS needs
   nothing for them.

Content comes from child plugins
   Cards, heroes, slides and responsive image overlays have no text field of their
   own. Whatever plugins a project offers, such as a text plugin, go inside
   them.
