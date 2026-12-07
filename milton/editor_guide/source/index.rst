Layout and content plugins
==========================

This chapter describes the plugins you build pages with: the **layout
plugins** that divide a page into sections, rows and columns, and the
**content plugins** for images, cards, heroes, collapsibles and sliders.

Every plugin has its own page with a picture of the result, a picture of its
form and an explanation of each field. The :doc:`cookbook <cookbook/index>`
at the end shows how to combine them into common layouts, step by step.

New to these plugins? Read :doc:`basics` first. It explains how plugins are
placed inside each other and which fields all of them share.

.. toctree::
   :maxdepth: 1
   :caption: Getting started

   basics

.. toctree::
   :maxdepth: 1
   :caption: Layout plugins

   layout/section
   layout/row
   layout/column
   layout/flex
   layout/divider

.. toctree::
   :maxdepth: 1
   :caption: Content plugins

   content/responsive_image
   content/card
   content/hero
   content/collapsible
   content/slider
   sizes

.. toctree::
   :maxdepth: 1
   :caption: Smaller screens

   responsive
   breakpoints

.. toctree::
   :maxdepth: 2
   :caption: Recipes

   cookbook/index


At a glance
-----------

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Plugin
     - Use it for
   * - :doc:`Section <layout/section>`
     - A band across the full width of the page. The outermost building
       block of a layout.
   * - :doc:`Row <layout/row>`
     - Placing things side by side, in columns.
   * - :doc:`Column <layout/column>`
     - One column of a row. Holds your content.
   * - :doc:`Flex layout <layout/flex>`
     - Lining up a few things freely: buttons in a line, an icon beside a
       text.
   * - :doc:`Divider <layout/divider>`
     - A line between two blocks of content.
   * - :doc:`Responsive image <content/responsive_image>`
     - An image, with an optional caption, link and content on top of it.
   * - :doc:`Card <content/card>`
     - A teaser: an image, a date and a link around a short text.
   * - :doc:`Hero <content/hero>`
     - A large opening area with a background image or video.
   * - :doc:`Collapsible <content/collapsible>`
     - Content that opens and closes, such as questions and answers.
   * - :doc:`Slider <content/slider>`
     - Slides that visitors swipe or click through.
