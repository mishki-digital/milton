Card
====

A card is a compact teaser: an image, a date and a short content, all of it
optionally a link. Cards work best several at a time, in the columns of a
row.

.. figure:: ../images/card/example.png
   :alt: Three cards side by side, each with an image, a date and a text
   :width: 100%

   Three cards in a row of three columns.


The form
--------

.. figure:: ../images/card/form.png
   :alt: The form of the Card plugin
   :width: 100%

Image
   An optional image from the media library, shown above the content.

Size set
   The shape the image is cut to, see :doc:`responsive_image`. Use the same size set
   for all cards of a row, so that their images have the same shape.

Alternative text
   Describes the image for people who cannot see it. Leave empty to use the
   text stored with the image file.

Caption
   A text shown with the image. Leave empty to use the caption stored with
   the image file.

Date
   An optional date shown with the card, for news and events.

Theme
   The look of the card. Only shown if your site offers themes for cards.

Link
   Folded away under *Link*. Makes the **whole card** a link.

Advanced settings
   Label, Type (only if your site offers more than one variant) and
   Attributes, see :doc:`../basics`.


What goes inside
----------------

The card's text. Add a text plugin, a heading or whatever your site offers
as children of the card. A card without children shows only its image and
date.

.. note::

   When the card has a link, the whole card is clickable. Do not put
   further links or buttons inside it then: a link inside a link does not
   work reliably.


Tips
----

* For a grid of cards, see :doc:`../cookbook/card_grid`.
* The structure board shows the label of a card, or the file name of its
  image. A label such as the headline makes cards easier to tell apart.
