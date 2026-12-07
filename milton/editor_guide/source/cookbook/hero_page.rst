A page that opens with a hero
=============================

A large opening image with a heading, followed by sections of content.

.. figure:: ../images/hero/example.png
   :alt: A hero with a heading and a text on a large image
   :width: 100%

Structure
---------

::

   Hero (image, full height)
   ├── Heading
   └── Text

   Section
   └── Row
       ├── Column
       │   └── Text
       └── Column
           └── Responsive image

   Section (theme)
   └── Text

Steps
-----

1. Add a **Hero** as the first plugin of the page:

   * choose an image and a large *Size set*,
   * tick **Full height** to let it fill the screen,
   * choose a theme, if your site offers one, that makes text readable on
     the image.

2. Inside the hero, add the heading and a short text.
3. Below the hero, add a **Section** with a two-column layout, see
   :doc:`two_columns`.
4. Add another **Section**. If your site offers themes for sections, choose
   one to set it apart.

Result
------

The hero fills the screen when the page opens. Visitors scroll down to the
sections below.

Variations
----------

* **A lower hero on phones:** in the hero's form, add a responsive rule
  for the narrowest breakpoint, **and lower**, with *Full height* at
  **No**.
* **A video in the background:** fill in *Background video* in the hero's
  form. Keep the image; it is shown while the video loads.
