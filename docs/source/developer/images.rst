Images
======

Pictures, cards, heroes and slides render their image through
``milton.images``: a filer image and an optional **size set** go in, an
``<img>`` with ``srcset`` and ``sizes`` comes out, or a ``<picture>`` where
the crop differs per screen width.

.. contents:: On this page
   :local:
   :depth: 1


Size sets
---------

A size set is a named crop with the sizes it is shown at, configured in
:ref:`MILTON_SIZE_SETS <setting-size-sets>`:

.. code-block:: python

   MILTON_SIZE_SETS = {
       "teaser": {
           "label": _("Teaser"),
           "width": 800,
           "aspect_ratio": 1.5,
           "sizes": [
               {"max_width": 480, "width": 440},
               {"max_width": 1024, "width": 640, "aspect_ratio": 1},
           ],
       },
   }

``width``
   The widest the image is shown, in CSS pixels.

``height``, ``aspect_ratio``
   The crop. ``aspect_ratio`` is width divided by height. Give any
   combination of width, height and aspect ratio; what is missing follows
   the image's own proportions.

``sizes``
   Optional. What differs on some screens: another width, another crop, or
   both. A size is for the screens up to its ``max_width``, from its
   ``min_width``, or between the two when it has both. A size without a
   crop of its own keeps the size set's.

   Where several sizes apply to a screen, the most specific one counts:
   sizes with both ends first, the smallest range first, then sizes with a
   ``max_width``, narrowest first, then sizes with a ``min_width``, widest
   first. The order in which they are written does not matter.

Editors pick a size set by its label in the plugin form. Without one, the
image is rendered in its own proportions.


.. _images-admin-size-sets:

Size sets from the admin
------------------------

The size sets in the setting are the site's own: the ones its templates and
layouts count on. Editors can add more in the Django admin, under
**Milton → Size sets**, and plugin forms offer both kinds in one list.

.. list-table::
   :header-rows: 1
   :widths: 26 37 37

   * -
     - From ``MILTON_SIZE_SETS``
     - From the admin
   * - Stored
     - In the settings, under version control.
     - In ``milton.models.ImageSizeSet``, with one
       ``milton.models.ImageSize`` per entry of ``sizes``.
   * - Changed by
     - A deployment.
     - Anyone with the model's permissions.
   * - In the admin
     - Named above the list, read-only.
     - Listed with its size and the number of plugins that use it.
   * - Cost of a lookup
     - None.
     - Two queries per image, three with sizes, four where a size is
       "and above" or "only".

How the two fit together:

* **Plugins store the name**, not a foreign key. A size set can move from
  the admin into the settings, or the other way, without touching a plugin.
* **The settings win.** The admin refuses a name that the settings have. If
  a name is added to the settings later, the row of the same name is
  ignored.
* **Names do not change.** The name of a row is read-only once it is saved.
* **Deleting is safe.** A plugin whose size set is gone renders its image as
  uploaded and logs a warning. The list in the admin shows how many plugins
  use a size set.
* **Sizes follow the breakpoints.** A size is for a :ref:`breakpoint
  <responsive-breakpoints>`, the site's or one that editors added, chosen
  by name. The size points at it with a foreign key, so it follows when the
  breakpoint's width changes.
* **A size applies to the breakpoint "and lower", "and above" or "only".**
  A breakpoint stands for the screens wider than the next narrower
  breakpoint, up to its own width: ``md`` is 481 to 768 pixels with the
  default breakpoints, see ``milton.breakpoints.get_bands()``. "md and
  lower" is then ``(max-width: 768px)``, "md and above"
  ``(min-width: 481px)`` and "md only" both together. "And lower" is the
  default. Adding a breakpoint in between moves where the next wider one
  begins.
* **Aspect ratios are written as editors write them**, ``3:2``, as in the
  slider form. ``1.5`` is read as well.

In code, both kinds look the same: ``milton.images.get_size_set("name")``
and ``{% milton_image image "name" %}`` find either, and
``milton.images.get_size_sets()`` returns all of them. The size sets of the
settings are never copied into the database.

Who may manage size sets is decided by the usual permissions of the two
models. To keep them out of the admin altogether, unregister the model in
one of the site's own ``admin.py``:

.. code-block:: python

   from django.contrib import admin
   from milton.models import ImageSizeSet

   admin.site.unregister(ImageSizeSet)

A change to a size set reaches a page when django CMS renders it the next
time, which is after its content cache expires (``CMS_CACHE_DURATIONS``,
60 seconds by default).


What is rendered
----------------

Never enlarged
   A size larger than the file is scaled down to what the file has, keeping
   the wanted proportions. A 300×200 image in an 800×400 size set is
   rendered at 300×150.

Candidates for high-density screens
   ``srcset`` offers each width the image is shown at once and twice as
   large, as far as the file allows. A candidate is left out when the next
   larger one is less than 1.2 times as wide, to limit the number of
   thumbnails.

Without ``sizes``, the breakpoints are the candidates
   A size set without ``sizes``, and an image without a size set, get a
   candidate for every width in ``MILTON_BREAKPOINTS`` that is narrower than
   the image.

``sizes`` follows the screen
   The image is taken to be as wide as the screen, up to its own width:
   ``(max-width: 800px) 100vw, 800px``.

   .. important::

      Milton cannot know how wide an image's slot in the layout is. An image
      that is shown narrower than the screen, say in one of three columns,
      should get a size set with that width, or browsers download more than
      they need.

Another crop per screen width becomes a ``<picture>``
   When a size changes the proportions, as the 1024px size above does, the
   image is rendered as a ``<picture>`` with a ``<source media>`` per size.
   A plain ``srcset`` cannot do this, because a browser picks from it by
   resolution and not by screen width. Once one size changes the crop, every
   size of the set becomes a source.

   .. code-block:: html

      <picture class="milton-image-set">
        <source media="(max-width: 480px)" srcset="… 440w, … 880w"
                sizes="(max-width: 440px) 100vw, 440px" width="440" height="293">
        <source media="(max-width: 1024px)" srcset="… 640w, … 1280w"
                sizes="(max-width: 640px) 100vw, 640px" width="640" height="640">
        <img class="milton-image" src="…" srcset="… 800w, … 1600w"
             sizes="(max-width: 800px) 100vw, 800px" width="800" height="533"
             alt="…" loading="lazy" decoding="async">
      </picture>

   The sources are in the order given under ``sizes`` above, because a
   browser takes the first one that matches the screen. A size with a
   ``min_width`` has ``(min-width: …)`` as its ``media``, one with both
   ends ``(min-width: …) and (max-width: …)``.

   The ``<picture>`` has the class ``milton-image-set`` and no box of its
   own (``display: contents``), so the ``<img>`` is styled the same with or
   without it.

Intrinsic size
   ``width`` and ``height`` are always set, so the page does not jump while
   images load.

Formats
   JPEG, PNG and WebP are resized. Anything else, such as SVG and GIF, is
   served unchanged. If a thumbnail cannot be generated, the original file
   is used and the error is logged; a broken file never breaks the page.


Thumbnails
----------

Thumbnails are made by easy-thumbnails on first render and cached by it. An
image gets up to about six per size set. They are cropped around the subject
location of the filer image if the project uses filer's thumbnail processor,
see :doc:`installation`.


In your own templates
---------------------

The ``milton_image`` tag renders any filer image the same way:

.. code-block:: django

   {% load milton %}

   {% milton_image article.image "teaser" %}
   {% milton_image article.image "hero" alt=article.title loading="eager" %}
   {% milton_image article.image css_class="article__image" %}

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Argument
     - Meaning
   * - ``image``
     - A filer image. Without one, nothing is rendered.
   * - ``size_set``
     - The name of a size set, or a ``milton.images.SizeSet``. Optional.
   * - ``alt``
     - Alternative text. Defaults to the file's own.
   * - ``loading``
     - ``"lazy"`` (default) or ``"eager"``.
   * - ``css_class``
     - Classes in addition to ``milton-image``.

In Python, ``milton.images.build_image(image, size_set)`` returns the same
data as a ``RenderedImage``, see :doc:`api`.

To change the markup of every image, override the template
``milton/image.html``.
