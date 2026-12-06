milton
======

Milton is a collection of structural plugins for **django CMS**: layout,
responsive pictures, cards, heroes, sliders and collapsibles, with responsive
rules per breakpoint on every plugin.

Milton ships **no visual design**. Its CSS and JavaScript only cover
mechanics: how a row divides into columns, how an image scales, how a
collapsible opens, how a slider moves. Colours, type, spacing values and
themes belong to the project that uses it.

This documentation has two parts:

:doc:`developer/index`
   For the people who build a site with milton: installing and configuring
   it, what every plugin renders, how to style it and how to extend it.

:doc:`editor/index`
   For the people who edit a site: what each plugin does and how to fill in
   its form, with recipes for common layouts. This part is written to be
   included in a site's own user documentation, see
   :doc:`developer/editor_guide`.


.. toctree::
   :maxdepth: 2
   :caption: Developer documentation

   developer/index


.. toctree::
   :maxdepth: 2
   :caption: Editor guide

   editor/index
