Frontend build
==============

Milton's stylesheet and scripts are built in ``frontend/`` with Vite, SCSS
and Aurelia 2, and written to ``milton/static/milton/``. **The built files
are committed**, so installing milton never needs Node.

.. code-block:: console

   cd frontend
   npm install
   npm run dev      # playground at index.html with the plugins' markup
   npm run build    # type-check, then write milton/static/milton/

CI builds the frontend and fails when the committed files are out of date.


What is built
-------------

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - File
     - Content
   * - ``milton.css``
     - The structural CSS of all plugins, with Swiper's structural CSS
   * - ``milton.js``
     - The custom elements ``<milton-collapsible>`` and ``<milton-slider>``
   * - ``chunks/swiper-*.js``
     - Swiper, loaded by ``milton.js`` when a page has a slider
   * - ``chunks/define-*.js``
     - Aurelia and the helper that registers custom elements, shared by
       ``milton.js`` and ``milton-admin.js``
   * - ``milton-admin.css``, ``milton-admin.js``
     - For the admin forms: the custom element
       ``<milton-responsive-rules>``, which edits a plugin's responsive
       rules, the script that hides settings that depend on another, and colour
       variables that follow django CMS's light and dark schemes. A form
       loads both through ``milton.forms.ADMIN_MEDIA``.

File names are stable, so templates can use ``{% static %}``. Cache busting
is left to the project's staticfiles storage.


Layout of the sources
---------------------

.. code-block:: text

   frontend/
     index.html                 playground with the plugins' markup
     src/
       styles/                  the structural CSS, one partial per plugin
         _config.scss           $grid-columns, $stack-below, gaps, alignments
       site/                    entry of milton.js and milton.css
         collapsible/           <milton-collapsible>
         slider/                <milton-slider> and the Swiper setup
         elements.ts            the custom elements by tag name
       admin/                   entry of milton-admin.js and milton-admin.css
         conditions.ts          hides settings that depend on another
         responsive-rules/      <milton-responsive-rules>
         elements.ts            the admin's custom elements by tag name
       shared/define.ts         registers Aurelia components as custom elements


Custom elements
---------------

Milton's markup is rendered by Django, so there is no Aurelia application to
start. Components are registered as **native custom elements** through
``@aurelia/web-components``:

* The browser upgrades an element wherever it appears, including content
  django CMS inserts after an edit. Nothing has to be initialised again
  when the CMS refreshes a plugin.
* The content inside an element stays ordinary page content and is never
  compiled by Aurelia, so whatever an editor puts in is safe from template
  syntax.

``<milton-collapsible>`` has a shadow root with two slots, which keeps its
mechanics (the open state, the height transition) away from the project's
CSS. ``<milton-slider>`` has no template and no shadow root: it starts
Swiper on the markup Django rendered and stops it when the element leaves
the page.

To add an element, write the component, add it to ``elements.ts``, include
``milton/includes/js.html`` in the plugin's template and run the build.


Rules for the CSS
-----------------

* Structure only. No colours, fonts, borders or spacing values, apart from
  fallbacks of custom properties.
* What a project may want to tune is a custom property with a fallback, and
  is listed in ``index.scss`` and in :ref:`styling-properties`.
* No media queries on the screen width, with the one exception of rows
  stacking below ``$stack-below``. The CSS of the responsive rules is not in
  the stylesheet: milton writes it into the page, from the plugins'
  ``get_rule_styles``, see :doc:`responsive`. A modifier class that a rule
  can set has to declare the same as ``get_rule_styles`` returns for it; a
  test compares them.
