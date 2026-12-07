Styling
=======

Milton's stylesheet, ``milton.css``, makes the plugins' markup work and
leaves every visual decision to the project. This page lists what the
project can hook into.

.. contents:: On this page
   :local:
   :depth: 1


What milton styles, and what it does not
----------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Milton does
     - The project does
   * - A row is a grid with a number of columns and a gap
     - How large the gaps are
   * - A section has a background layer and an inner container
     - Section padding, the container's width, backgrounds
   * - An overlay lies over its responsive image in one of nine positions
     - How overlay content looks
   * - A hero's image or video covers the hero
     - The hero's height and its content
   * - A collapsible opens and closes with a height transition
     - How trigger and content look, an open/closed indicator
   * - A slider slides; its controls exist and work
     - How buttons and pagination look
   * - Theme and type classes are rendered
     - Everything those classes mean
   * - The CSS of the editors' responsive rules is written into the page,
       see :doc:`responsive`
     - The site's own responsive styles, with the breakpoints from
       ``manage.py milton_scss`` (:ref:`responsive-scss`)

A fresh installation therefore looks unstyled. That is intended.


Class names
-----------

Markup uses plain class names, joined with single hyphens:

.. code-block:: text

   row                a plugin's own class
   section-inner      a part of a plugin
   row-gap-md         an option of a plugin
   rules-af78b9ba     the scope of a plugin's responsive rules

Only the custom elements (``<milton-slider>``, ``<milton-collapsible>``) and
the custom properties (``--milton-gap``) carry milton's name.

Responsive rules have no classes of their own. Milton writes their CSS into
the page with selectors of two classes, ``.rules-af78b9ba.row``, which win
over the single classes of milton and of the project, see
:ref:`responsive-generated-css`. The scope changes with every edit of the
rules, so do not style it.

The classes each plugin renders are listed in :doc:`plugins`. Themes and
template variants add ``-theme-<value>`` and ``-type-<value>``:

.. code-block:: css

   .section-theme-dark {
     color: white;
   }

   .section-theme-dark > .section-background {
     background: #111;
   }


.. _styling-properties:

Custom properties
-----------------

These properties tune the structural CSS. Set them on ``:root`` or on any
ancestor, for example per theme:

.. list-table::
   :header-rows: 1
   :widths: 38 42 20

   * - Property
     - Purpose
     - Fallback
   * - ``--milton-gap``
     - Default gap of rows and flex layouts
     - ``1rem``
   * - ``--milton-gap-sm``, ``-md``, ``-lg``, ``-xl``
     - The gap sizes editors can pick
     - ``0.5rem``, ``1rem``, ``2rem``, ``4rem``
   * - ``--milton-section-padding``
     - Vertical padding of sections
     - ``0``
   * - ``--milton-container-max-width``
     - Width limit of a section's content
     - none
   * - ``--milton-container-padding``
     - Side padding of a section's content
     - ``0``
   * - ``--milton-hero-min-height``
     - Least height of a hero
     - ``0``
   * - ``--milton-collapsible-duration``
     - Length of a collapsible's open/close transition
     - ``300ms``
   * - ``--milton-collapsible-easing``
     - Its timing function
     - ``ease``

.. code-block:: css

   :root {
     --milton-gap: 1.5rem;
     --milton-section-padding: clamp(2rem, 6vw, 6rem);
     --milton-container-max-width: 72rem;
     --milton-container-padding: 1.25rem;
   }


.. _styling-stacking:

Rows on small screens
---------------------

Rows stack into one column below 640px. This is the only media query in
milton's stylesheet, so that a layout works on a phone before a project has
written any CSS.

A row does **not** stack when

* "Keep columns on mobile" is ticked on it, or
* it has a :doc:`responsive rule <responsive>` for its number of columns.
  The rules then say what happens on small screens, and milton's stacking
  does not compete with them.

In both cases the row has the class ``row-keep-columns``.


.. _styling-collapsible:

Collapsible
-----------

A collapsible is the custom element ``<milton-collapsible>`` with a shadow
root. The trigger and the content an editor puts in are ordinary page
content, so they are styled as usual:

.. code-block:: css

   .collapsible-trigger { font-weight: 600; padding: 1rem 0; }
   .collapsible-content { padding-bottom: 1rem; }

   /* An indicator that follows the state. */
   .collapsible-trigger::after { content: "+"; float: right; }
   milton-collapsible[open] .collapsible-trigger::after { content: "–"; }

The element's own two parts, the button around the trigger and the box
around the content, are reached with ``::part``:

.. code-block:: css

   milton-collapsible::part(trigger):focus-visible { outline: 2px solid; }
   milton-collapsible::part(content) { border-bottom: 1px solid; }

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Hook
     - Meaning
   * - ``open`` attribute and property
     - Whether the content is shown. Set it from a script to open or close
       the element.
   * - ``group`` attribute
     - Elements sharing a group close each other.
   * - ``id``
     - Following a link to ``#id`` opens the element; opening it updates
       the page address.
   * - ``milton:toggle`` event
     - Fired on the element when it opens or closes, with
       ``event.detail.open``. It bubbles.

The transition is skipped for visitors who prefer reduced motion. Without
JavaScript the content is simply visible.


.. _styling-slider:

Slider
------

A slider is the custom element ``<milton-slider>`` around a `Swiper
<https://swiperjs.com>`_ instance. It has no shadow root. Milton ships
Swiper's structural CSS only, so the controls are plain elements for the
project to style:

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Selector
     - What it is
   * - ``.slider-button-prev``, ``-next``
     - The navigation buttons, with the text "Previous" and "Next"
   * - ``.slider-button-disabled``
     - A button at the first or last slide
   * - ``.slider-button-locked``
     - Both buttons when all slides fit and there is nothing to slide
   * - ``.slider-pagination``
     - The pagination container
   * - ``.swiper-navigation-disabled``, ``.swiper-pagination-disabled``
     - On the ``.swiper`` element where a responsive rule switches the
       buttons or the pagination off. Milton's CSS hides them then.
   * - ``.slider-bullet``, ``-active``
     - One numbered button per slide position
   * - ``.slide``, ``-media``, ``-image``, ``-caption``,
       ``-content``
     - A slide and its parts. The content lies over the image.

With an aspect ratio, the slider has the class
``slider-aspect-ratio`` and every slide the same shape: the image
fills it, and content that does not fit is cut off.

The element fires ``milton:slide-change`` with ``event.detail.index``. The
Swiper instance is available as
``element.querySelector(".swiper").swiper``. Swiper itself is loaded as a
separate file, and only on pages that have a slider.

Autoplay pauses while the pointer is over the slider and is off for
visitors who prefer reduced motion. Without JavaScript the slides can be
scrolled sideways.


.. _styling-bundling:

Bundling milton's assets yourself
---------------------------------

Milton's templates load ``milton/milton.css`` and ``milton/milton.js``
through two small templates. To make them part of the project's own bundle
instead, override both with empty templates:

.. code-block:: text

   templates/milton/includes/css.html
   templates/milton/includes/js.html

and import milton's sources or built files in the project's build.
``frontend/src/site/elements.ts`` exports the custom elements by tag name
for projects that run their own Aurelia build.


.. _styling-compiling:

Compiling the SCSS with other values
------------------------------------

Two values cannot be custom properties, because they generate selectors and
a media query. They are fixed when the stylesheet is compiled:

.. list-table::
   :header-rows: 1
   :widths: 26 54 20

   * - Variable
     - Meaning
     - Default
   * - ``$grid-columns``
     - Highest column count, width and offset that get a class
     - ``12``
   * - ``$stack-below``
     - Rows stack on screens narrower than this
     - ``640px``

To change them, compile ``frontend/src/styles`` in the project's own build
and leave out the shipped stylesheet as described above:

.. code-block:: scss

   @use "path/to/milton/frontend/src/styles" with (
     $grid-columns: 16,
     $stack-below: 768px
   );

Keep ``MILTON_GRID_COLUMNS`` in step with ``$grid-columns``.
