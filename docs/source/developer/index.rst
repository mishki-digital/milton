Developer documentation
=======================

This part is for developers who add milton to a django CMS project.

Start with :doc:`installation` and :doc:`settings`. :doc:`plugins` describes
what each plugin stores and renders. :doc:`responsive`, :doc:`images` and
:doc:`styling` cover the three areas a project has to do something about:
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
   Every plugin form has a section per breakpoint, where the plugin's layout
   fields can be set again for "screens up to" that width. Milton renders the
   rules as classes; the project writes the media queries. Editors can
   add breakpoints of their own, for which milton writes the CSS itself.

Content comes from child plugins
   Cards, heroes, slides and responsive image overlays have no text field of their
   own. Whatever plugins a project offers, such as a text plugin, go inside
   them.
