Responsive image
================

The responsive image plugin shows an image from the media library, with an optional
caption and link. The image adapts to the screen by itself: phones get a
small file, large and sharp screens a large one.

.. figure:: ../images/responsive_image/example.png
   :alt: An image with a caption below it
   :width: 100%

   An image with a caption.


The form
--------

.. figure:: ../images/responsive_image/form.png
   :alt: The form of the Responsive image plugin
   :width: 100%

Image
   The image from the media library. Choose an existing one or upload a new
   one.

Size set
   The shape the image is cut to and the sizes it is delivered in, for
   example *Teaser* or *Square*. Leave empty to show the image in its own
   shape. Only shown if your site has size sets. Where they come from and
   how to add one is explained in :doc:`../sizes`.

Alternative text
   Describes the image for people who cannot see it, and for search
   engines. Leave empty to use the alternative text stored with the image
   file. Fill it in when the image means something else in this place.

Caption
   A text shown with the image: a description, the photographer, a
   copyright note. Leave empty to use the caption stored with the image
   file.

Link
   Folded away under *Link*. Makes the image a link. *Link target* decides
   whether it opens in a new window.

Advanced settings
   Label
      A name for the structure board. Without one, the file name is shown.

   Type
      A variant of the image. Only shown if your site offers more than
      one.

   Loading
      *Lazy* loads the image only when a visitor scrolls near it, which
      makes pages faster. Choose *Eager* for an image that is visible right
      at the top of the page, so that it appears at once.

   Attributes
      See :doc:`../basics`.


Good to know
------------

Choosing the size set
   A size set says how wide the image is shown at most. Choose the one that
   fits the place: a small one for an image in a narrow column, a large
   one for an image across the page. An image in a narrow column without a
   size set works, but visitors download a larger file than they need.

Images are never enlarged
   An image that is smaller than its size set asks for is shown in its own
   size. Upload images that are at least as large as the place they are
   shown in, and twice as large if they should be sharp on high-resolution
   screens.

What is kept when an image is cut
   When a size set cuts an image to another shape, the part around the
   image's **subject location** is kept. Set it in the media library, on
   the image itself, by moving the marker onto the most important part of
   the image.

Another cut on phones
   Some size sets use another shape on small screens, for example a wide
   strip on desktops and a square on phones. This happens by itself; set
   the subject location so that both cuts work.


Responsive image overlay
------------------------

A responsive image overlay places content **on top of** an image: a title, a badge,
a button. Add it inside the image, and put the content inside the
overlay.

.. figure:: ../images/responsive_image/overlay.png
   :alt: An image with a text in its bottom right corner
   :width: 100%

   An image with an overlay at the bottom right.

.. figure:: ../images/responsive_image/overlay_form.png
   :alt: The form of the Responsive image overlay plugin
   :width: 100%

Label
   A name for the structure board. Without one, the position is shown.

Position
   Where the content sits on the image: one of nine positions, from *Top
   left* to *Bottom right*.

Theme
   The look of the overlay, for example light text on a dark shade. Only
   shown if your site offers themes for overlays.

An image can have several overlays, in different positions. With a rule in
the section *Responsive rules*, the position can differ on smaller screens,
see :doc:`../responsive`.

.. tip::

   Text on an image is only readable where the image is calm. Choose the
   position, and a theme if there is one, to match the image.
