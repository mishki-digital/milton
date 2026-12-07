Hero
====

A hero is a large area with an image or a video in the background and
content on top of it. It usually opens a page.

.. figure:: ../images/hero/example.png
   :alt: A large image with a heading and a text on top of it
   :width: 100%

   A hero with a background image, a heading and a text.


On the page
-----------

The image or video fills the whole hero and is cut to fit it, whatever the
screen's shape. The hero is as tall as its content needs, or as tall as the
browser window with *Full height*.


The form
--------

.. figure:: ../images/hero/form.png
   :alt: The form of the Hero plugin
   :width: 100%

Image
   The background image from the media library.

Size set
   The sizes the image is delivered in, see :doc:`responsive_image`. Choose a large
   one: a hero is as wide as the page.

Alternative text
   Describes the image for people who cannot see it. Leave empty to use the
   text stored with the image file.

Full height
   Makes the hero at least as tall as the browser window, so that it fills
   the screen when the page opens.

Theme
   The look of the hero's content, for example light text for a dark
   image. Only shown if your site offers themes for heroes.

Background video
   Folded away. A video that plays in the background, silently and in a
   loop.

   Background video URL
      The address of the video file.

   Background video type
      The format of the file: MP4, WebM or Ogg.

   Background video poster
      An image shown until the video plays.

Link
   Folded away under *Link*. Makes the hero's content a link.

Advanced settings
   Label, Type (only if your site offers more than one variant) and
   Attributes, see :doc:`../basics`.

Responsive rules
   *Full height* on or off, or the visibility, on some screens, see
   :doc:`../responsive`.


What goes inside
----------------

The content shown on top of the background: a heading, a text, a button.
Add them as children of the hero.


Good to know
------------

* Because the image is cut to fit the hero, its edges are lost on some
  screens. Use images whose important part is in the middle, and set the
  subject location in the media library.
* Keep a background video short and small. When there is an image as well,
  it is shown while the video loads.
* *Full height* can be switched off for smaller screens with a responsive
  rule, see :doc:`../responsive`.
