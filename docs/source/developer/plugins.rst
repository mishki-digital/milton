Plugin reference
================

What each plugin stores and what it renders. The :doc:`editor guide
</editor/index>` describes the same plugins from an editor's point of view,
with screenshots of the forms.

.. contents:: On this page
   :local:
   :depth: 2


Overview
--------

.. list-table::
   :header-rows: 1
   :widths: 20 34 22 24

   * - Plugin
     - Plugin class
     - Model
     - Module in the plugin picker
   * - Section
     - ``SectionPlugin``
     - ``Section``
     - Layout
   * - Row
     - ``RowPlugin``
     - ``Row``
     - Layout
   * - Column
     - ``ColumnPlugin``
     - ``Column``
     - Layout
   * - Flex layout
     - ``FlexPlugin``
     - ``Flex``
     - Layout
   * - Divider
     - ``DividerPlugin``
     - ``Divider``
     - Layout
   * - Responsive image
     - ``ResponsiveImagePlugin``
     - ``ResponsiveImage``
     - Content
   * - Responsive image overlay
     - ``ResponsiveImageOverlayPlugin``
     - ``ResponsiveImageOverlay``
     - Content
   * - Card
     - ``CardPlugin``
     - ``Card``
     - Content
   * - Hero
     - ``HeroPlugin``
     - ``Hero``
     - Content
   * - Collapsible
     - ``CollapsiblePlugin``
     - ``Collapsible``
     - Content
   * - Collapsible trigger
     - ``CollapsibleTriggerPlugin``
     - ``CMSPlugin`` (no settings)
     - Content
   * - Slider
     - ``SliderPlugin``
     - ``Slider``
     - Content
   * - Slide
     - ``SlidePlugin``
     - ``Slide``
     - Content

Plugin classes are in ``milton.cms_plugins`` and models in ``milton.models``.
All models are classic ``CMSPlugin`` models.


What every plugin has
---------------------

Every model is based on ``milton.models.base.MiltonPlugin`` and every plugin
class on ``milton.cms_plugins.base.MiltonPluginBase``. That gives each plugin:

``label``
   An optional name that is only shown in the structure board.

``attributes``
   Extra HTML attributes for the plugin's root element, from
   djangocms-attributes-field. A ``class`` entered here is merged with
   milton's own classes into one ``class`` attribute.

``responsive``
   The plugin's :doc:`responsive rules <responsive>`, as a JSON list. The
   field is not editable itself; the last section of the plugin form,
   "Responsive rules", edits it.

Class names
   The root element has the plugin's block class, such as ``row``, a
   modifier class per option that is set, such as ``row-gap-md``, and,
   where the plugin has responsive rules, the scope class of their CSS,
   such as ``rules-af78b9ba``. Options left at their default add no class.

Themes and template variants
   Where a plugin has a "Theme" or "Type" field, its choices come from
   :doc:`settings <settings>`, and the field is hidden while there is
   nothing to choose.


Layout
------

Section
~~~~~~~

A full-width band with a background layer and a width-limited inner
container. Sections are meant as the top level of a page.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``section_type``
     - Template variant from ``MILTON_SECTION_TYPES``.
   * - ``theme``
     - Theme from ``MILTON_SECTION_THEMES``.
   * - ``padding``
     - Empty for padding above and below, or ``top``, ``bottom``, ``none``.
   * - ``hidden``
     - A hidden section renders nothing at all. It is marked "(hidden)" in
       the structure board, and greyed out there on django CMS 5.1.
   * - ``tag_type``
     - The HTML tag, from ``MILTON_TAG_CHOICES``.

.. code-block:: html
   :force:

   <div class="section section-theme-dark section-padding-top">
     <div class="section-background"></div>
     <div class="section-inner">
       <!-- child plugins -->
     </div>
   </div>

Modifiers: ``type-<value>`` (not for ``default``), ``theme-<value>``,
``padding-top``, ``padding-bottom``, ``padding-none``.

The amount of padding, the width limit of the inner container and its side
padding are custom properties, see :ref:`styling-properties`. The background
layer is an empty element behind the content for the project to style, for
example with a colour per theme.


Row
~~~

A CSS grid. Without a number of columns, every child gets an equal share of
the row. With one, children fill that many tracks and may span or skip some.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Meaning
   * - ``theme``
     - Theme from ``MILTON_ROW_THEMES``.
   * - ``columns``
     - Number of grid tracks, 1 to ``MILTON_GRID_COLUMNS``. Empty for equal
       shares.
   * - ``gap``
     - Empty for the default gap, or ``none``, ``sm``, ``md``, ``lg``, ``xl``.
   * - ``justify``
     - Horizontal alignment of the content within each column
       (``justify-items``): ``start``, ``center``, ``end``, ``stretch``,
       ``baseline``.
   * - ``align``
     - Vertical alignment of the columns within the row (``align-items``),
       same values.
   * - ``reverse``
     - Lays the columns out last to first.
   * - ``keep_columns_on_mobile``
     - Keeps the columns side by side below 640px, where a row otherwise
       stacks into one column.
   * - ``tag_type``
     - The HTML tag.

.. code-block:: html
   :force:

   <div class="row row-columns-3 row-gap-lg">
     <!-- columns -->
   </div>

Modifiers: ``theme-<value>``, ``columns-<n>``, ``gap-<size>``,
``justify-<value>``, ``align-<value>``, ``reverse``, ``keep-columns``.

Responsive fields: ``columns``, ``gap``, ``justify``, ``align``, ``reverse``.

``keep-columns`` is also set when the row has a responsive rule for its
number of columns, so that milton's own stacking does not compete with the
rule. See :ref:`styling-stacking`.


Column
~~~~~~

A child of a row. It can only be added to a row.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``theme``
     - Theme from ``MILTON_COLUMN_THEMES``.
   * - ``span``
     - "Width": the number of grid tracks the column spans. Empty for one.
   * - ``offset``
     - Number of tracks to leave empty before the column.
   * - ``justify``
     - Vertical distribution of the content (``justify-content``):
       ``start``, ``center``, ``end``, ``between``, ``around``, ``evenly``.
   * - ``align``
     - Horizontal alignment of the content (``align-items``): ``start``,
       ``center``, ``end``, ``stretch``, ``baseline``.
   * - ``tag_type``
     - The HTML tag.

.. code-block:: html
   :force:

   <div class="column column-span-6 column-offset-2">
     <!-- child plugins -->
   </div>

Modifiers: ``theme-<value>``, ``span-<n>``, ``offset-<n>``,
``justify-<value>``, ``align-<value>``.

Responsive fields: ``span``, ``offset``, ``justify``, ``align``.

A column is a vertical flex container, which is why "justify" is the
vertical direction here. Validation rejects a width outside the grid and an
offset that, together with the width, exceeds it.


Flex layout
~~~~~~~~~~~

A free-form flex container, for anything that is not a grid: a line of
buttons, an icon next to a text, a stack with even spacing.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``direction``
     - ``row`` (default), ``row-reverse``, ``column``, ``column-reverse``.
   * - ``justify``
     - Distribution of the items along the direction.
   * - ``align``
     - Alignment of the items across the direction.
   * - ``gap``
     - As for a row.
   * - ``wrap``
     - Lets items wrap onto a new line.
   * - ``width``
     - ``full`` (default) or ``fit``, which makes the container only as
       wide as its content.
   * - ``tag_type``
     - The HTML tag.

Modifiers: the direction by itself (``flex-column``), ``gap-<size>``,
``justify-<value>``, ``align-<value>``, ``wrap``, ``fit``.

Responsive fields: ``direction``, ``gap``, ``justify``, ``align``, ``wrap``.


Divider
~~~~~~~

A thematic break. It has no fields beyond the shared ones and renders
``<hr class="divider">``.


Content
-------

Responsive image
~~~~~~~~~~~~~~~~

A responsive image from a filer image. See :doc:`images` for how the
``srcset``, ``sizes`` and ``<picture>`` are built.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``image``
     - The filer image. Required in the form.
   * - ``size_set``
     - The name of a size set, from ``MILTON_SIZE_SETS`` or from the
       admin. Empty to use the image as uploaded.
   * - ``alt_text``
     - Alternative text. Defaults to the file's own alternative text.
   * - ``caption``
     - Defaults to the file's caption, then to its author.
   * - ``link``, ``link_target``
     - An optional link around the image, from djangocms-link. The target
       is empty or ``_blank``.
   * - ``responsive_image_type``
     - Template variant from ``MILTON_RESPONSIVE_IMAGE_TYPES``.
   * - ``loading``
     - ``lazy`` (default) or ``eager``.

.. code-block:: html
   :force:

   <figure class="responsive-image">
     <div class="responsive-image-media">
       <a class="responsive-image-link" href="…">
         <img class="image responsive-image-image" src="…" srcset="…" sizes="…"
              width="800" height="533" alt="…" loading="lazy" decoding="async">
       </a>
       <!-- responsive image overlays -->
     </div>
     <figcaption class="responsive-image-caption">…</figcaption>
   </figure>

A responsive image whose image has been deleted renders nothing. Its only possible
children are responsive image overlays.


Responsive image overlay
~~~~~~~~~~~~~~~~~~~~~~~~

A child of a responsive image: content laid over the image, such as a title or a
badge.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``placement``
     - "Position": one of nine, ``top-left`` to ``bottom-right``, with
       ``center`` as the default.
   * - ``theme``
     - Theme from ``MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES``.

Modifiers: the position by itself (``responsive-image-overlay-bottom-right``)
and ``theme-<value>``.

Responsive fields: ``placement``.

The field is named ``placement`` because ``CMSPlugin`` already uses
``position`` for a plugin's order.


Card
~~~~

An optional image, date and link around content from child plugins.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``image``, ``size_set``, ``alt_text``, ``caption``
     - As for a responsive image, but the image is optional.
   * - ``date``
     - An optional date, rendered as a ``<time>``.
   * - ``theme``
     - Theme from ``MILTON_CARD_THEMES``.
   * - ``link``, ``link_target``
     - An optional link around the whole card.
   * - ``card_type``
     - Template variant from ``MILTON_CARD_TYPES``.

.. code-block:: html
   :force:

   <div class="card card-theme-outlined">
     <a class="card-link" href="…">
       <figure class="card-media">
         <img class="image card-image" …>
         <figcaption class="card-caption">…</figcaption>
       </figure>
       <div class="card-content">
         <time class="card-date" datetime="2026-12-06">…</time>
         <!-- child plugins -->
       </div>
     </a>
   </div>

.. note::

   With a link set, the whole card is one ``<a>``. Child plugins that render
   links of their own would then be nested links, which HTML does not allow.


Hero
~~~~

A background image and/or a looping video behind content from child plugins.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Meaning
   * - ``image``, ``size_set``, ``alt_text``
     - The background image. It is loaded eagerly.
   * - ``full_height``
     - Makes the hero at least as tall as the browser window.
   * - ``theme``
     - Theme from ``MILTON_HERO_THEMES``.
   * - ``video_url``, ``video_type``, ``video_poster``
     - A background video: the address of a video file, its MIME type
       (MP4, WebM or Ogg) and a filer image shown until it plays. The video
       plays muted, in a loop and inline.
   * - ``link``, ``link_target``
     - An optional link around the content.
   * - ``hero_type``
     - Template variant from ``MILTON_HERO_TYPES``.

.. code-block:: html
   :force:

   <div class="hero hero-full-height">
     <div class="hero-media">
       <img class="image hero-image" …>
       <video class="hero-video" autoplay muted loop playsinline poster="…">
         <source src="…" type="video/mp4">
       </video>
     </div>
     <div class="hero-content">
       <!-- child plugins -->
     </div>
   </div>

Modifiers: ``type-<value>``, ``theme-<value>``, ``full-height``.

Responsive fields: ``full_height``.

The media layer fills the hero and the image and video cover it
(``object-fit: cover``). The hero is as tall as its content, at least
``--milton-hero-min-height``.


Collapsible
~~~~~~~~~~~

Content that opens and closes, rendered as the ``<milton-collapsible>``
custom element.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Field
     - Meaning
   * - ``trigger_text``
     - The text of the trigger, unless a collapsible trigger plugin is
       added.
   * - ``is_open``
     - "Initially open".
   * - ``group``
     - Collapsibles sharing a group act as an accordion: opening one
       closes the others.
   * - ``anchor``
     - Becomes the element's ``id``. Following a link to ``#anchor`` opens
       the collapsible, and opening it updates the page address.

.. code-block:: html
   :force:

   <milton-collapsible class="collapsible" id="shipping" group="faq" open>
     <div slot="trigger" class="collapsible-trigger">How long does shipping take?</div>
     <div class="collapsible-content">
       <!-- child plugins -->
     </div>
   </milton-collapsible>

For a trigger that is more than text, add a **collapsible trigger** as a
child. It has no settings and no markup of its own: the plugins inside it
become the trigger, and every other child of the collapsible is its content.
On django CMS 5.1 the trigger is a slot in the structure board and is not
opened for editing.

See :ref:`styling-collapsible` for the element's parts and its event.


Slider
~~~~~~

A slider of slides, rendered as the ``<milton-slider>`` custom element around
a `Swiper <https://swiperjs.com>`_ instance. Its only possible children are
slides.

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Field
     - Meaning
   * - ``slides_per_view``
     - Empty for the default, ``auto`` (each slide keeps its own width) or
       ``1`` to ``6``.
   * - ``slides_per_group``
     - Number of slides that move at a time. 1 by default.
   * - ``space_between``
     - Distance between slides in pixels. Empty for the default.
   * - ``aspect_ratio``
     - Fits every slide into one shape, written as ``16:9``, ``16/9`` or
       ``1.78``. Empty to let slides keep their own height.
   * - ``effect``
     - Empty for the default, ``slide`` or ``fade``. Fading always shows
       one slide at a time.
   * - ``speed``
     - Duration of the transition in milliseconds. Empty for the default.
   * - ``loop``
     - Continue with the first slide after the last. On by default.
   * - ``centered_slides``
     - Yes, no or the default.
   * - ``autoplay``, ``autoplay_delay``
     - Yes, no or the default, and the time each slide stays (5000 ms).
   * - ``navigation``
     - Previous and next buttons: yes, no or the default.
   * - ``pagination``
     - Empty for none, ``bullets`` or ``fraction``.
   * - ``keyboard``
     - Lets the arrow keys change slides. On by default.
   * - ``size_set``
     - The size set for the images of all slides.
   * - ``initial_slide``
     - Number of the slide shown first, counted from 1.
   * - ``slides_offset_before``, ``slides_offset_after``
     - Empty space before the first and after the last slide, in pixels.

"The default" is the project's :ref:`MILTON_SLIDER_DEFAULTS
<setting-slider-defaults>`.

**The form shows what applies.** Settings that depend on another setting
are hidden until that one is on, and a section whose settings are all hidden
goes with them: the section "Slides" while the effect is "Slide", the
autoplay delay while autoplay is on. An empty field follows
``MILTON_SLIDER_DEFAULTS``, so the default decides whether "empty" counts as
on. The form marks such a field with ``milton.forms.show_when()`` and the
admin script does the hiding; see :ref:`extending-show-when`.

.. _plugins-slider-rules:

**Responsive rules.** A slider has :doc:`responsive rules <responsive>`
like every plugin, in the last section of its form and stored in
``slider.responsive``. A rule is for a :ref:`breakpoint
<responsive-breakpoints>`, the site's or one that editors added, "and
lower", "and above" or "only". What it can change are the slider's own
settings, which ``SliderPlugin.get_rule_settings()`` returns instead of
model fields, and the visibility. Its ``settings`` are one or more of these,
each with another value:

.. list-table::
   :header-rows: 1
   :widths: 30 26 44

   * - Setting
     - Swiper
     - Value
   * - ``slides_per_view``
     - ``slidesPerView``
     - ``"auto"`` or ``"1"`` to ``"6"``
   * - ``slides_per_group``
     - ``slidesPerGroup``
     - A number from 1
   * - ``space_between``
     - ``spaceBetween``
     - Pixels
   * - ``centered_slides``
     - ``centeredSlides``
     - ``true`` or ``false``
   * - ``slides_offset_before``, ``slides_offset_after``
     - ``slidesOffsetBefore``, ``slidesOffsetAfter``
     - Pixels
   * - ``speed``
     - ``speed``
     - Milliseconds, from 1
   * - ``loop``
     - ``loop``
     - ``true`` or ``false``
   * - ``navigation``
     - ``navigation.enabled``
     - ``true`` or ``false``
   * - ``pagination``
     - ``pagination.enabled``
     - ``true`` or ``false``
   * - ``allow_touch_move``
     - ``allowTouchMove``
     - ``true`` or ``false``
   * - ``visibility``
     - None: it is CSS
     - ``"hidden"`` or ``"only"``

Apart from the visibility, this is what Swiper can change at a breakpoint,
of the things milton's slider uses. The list is
``milton.models.slider.RULE_SETTINGS``, of ``SliderSetting``: a
``RuleSetting`` with Swiper's name for the option. Left out are
``enabled``, which leaves a slider in the wrong place when the window is
resized across the breakpoint, and ``direction`` and ``grid``, which
milton's slider does not have. The effect, autoplay and the keyboard cannot
change at a breakpoint. While the effect is "fade", the settings of a rule
that are about several slides side by side are not used.

Where several rules change the same setting on a screen, the most specific
rule counts, setting by setting: "only" first, the smallest range first,
then "and lower", narrowest first, then "and above", widest first. What a
rule does not set comes from the next rule that applies, then from the
slider.

The slider has no ``responsive_fields``, so milton writes no CSS for these
settings: they are passed to the slider script.
``Slider.get_options()`` turns them into Swiper's ``breakpoints``. Swiper
applies a breakpoint from a width on and keeps what the breakpoint does not
mention, so every breakpoint names every setting that any rule changes, and
the values for the narrowest screens are the top level:

.. code-block:: python

   # Three slides per view; "md and lower": one, without buttons.
   {
       "slidesPerView": 1,
       "navigation": False,
       "breakpoints": {"769": {"slidesPerView": 3, "navigation": True}},
       ...
   }

``navigation`` and ``pagination`` are in the options where some screen shows
them, as booleans, and the buttons and the pagination are then in the page.
Where a rule switches them off, Swiper marks its element and milton's CSS
hides them. A slider whose rules are all "and lower" on the site's own
breakpoints costs no query when it is rendered; any other rule costs one.

The visibility is the one setting of a slider's rules that is CSS: milton
writes it into the page as for every plugin, see
:ref:`responsive-generated-css`.

**Aspect ratio and images.** With an aspect ratio, slide images are cropped
to it whatever the size set says, so every slide of one slider has the same
shape.

.. code-block:: html
   :force:

   <milton-slider class="slider slider-aspect-ratio" role="region"
                  aria-roledescription="carousel" aria-label="Slider">
     <div class="swiper slider-viewport">
       <div class="swiper-wrapper slider-track">
         <!-- slides -->
       </div>
     </div>
     <button type="button" class="slider-button slider-button-prev">Previous</button>
     <button type="button" class="slider-button slider-button-next">Next</button>
     <div class="slider-pagination"></div>
     <script type="application/json">{"slidesPerView": 3, …}</script>
   </milton-slider>

See :ref:`styling-slider` for the controls and the element's event.


Slide
~~~~~

A child of a slider: an optional image behind content from child plugins.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Field
     - Meaning
   * - ``image``, ``alt_text``, ``caption``
     - The slide's image. Its size set is the slider's. The first slide's
       image is loaded eagerly, the others lazily.
   * - ``theme``
     - Theme from ``MILTON_SLIDE_THEMES``.
   * - ``link``, ``link_target``
     - An optional link around the slide.

.. code-block:: html
   :force:

   <div class="slide swiper-slide">
     <figure class="slide-media">
       <img class="image slide-image" …>
       <figcaption class="slide-caption">…</figcaption>
     </figure>
     <div class="slide-content">
       <!-- child plugins -->
     </div>
   </div>
