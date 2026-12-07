Size sets for images
====================

A size set is a named shape and size for images, such as *Teaser* or
*Square*. Responsive images, cards, heroes and sliders have a **Size set** field, and
the image is cut and delivered as the chosen size set says.

Some size sets come with your site. They fit its layouts and cannot be
changed. If your site lets you, you can add your own to them.

.. figure:: images/sizes/list.png
   :alt: The list of size sets in the administration
   :width: 100%

   The size sets of the site are named above the list. Below are the ones
   that were added.


Where to find them
------------------

In the administration, open **Size sets**. If you do not see this entry, you
do not have the permission to manage size sets; ask your site's
administrator.

The list shows every added size set with its size and how many plugins use
it.


Adding a size set
-----------------

Choose **Add size set**.

.. figure:: images/sizes/form.png
   :alt: The form of a size set
   :width: 100%

   The size set *Portrait*: a square on the narrowest screens, a wider
   image on the widest ones.

Label
   The name editors see in the *Size set* field of a plugin. Say what it is
   for: *Portrait*, *Logo*, *Team photo*.

Name
   A short name without spaces, filled in from the label. Plugins remember
   the size set by this name, so it cannot be changed after saving.

Width
   The width the image is shown at most, in pixels.

Height
   The height in pixels. Usually left empty: the height then follows from
   the width.

Aspect ratio
   The shape the image is cut to, written as width to height: ``3:2`` for a
   landscape photo, ``1:1`` for a square, ``3:4`` for a portrait. Leave
   empty to keep the shape of each image.

At least one of width, height and aspect ratio is needed. Common
combinations:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - You fill in
     - The image is
   * - Width
     - made that wide, in its own shape.
   * - Width and aspect ratio
     - cut to the shape and made that wide.
   * - Aspect ratio
     - cut to the shape, in its full size.
   * - Height
     - made that high, in its own shape. Good for logos in a line.


Sizes for breakpoints
---------------------

On a phone, an image that is 600 pixels wide on a desktop may only need
300. Below the main fields, under **Sizes for breakpoints**, you can add
one line for each group of screens that should get another size:

Breakpoint
   One of the :doc:`breakpoints <breakpoints>`, chosen by its name. Behind
   the name are the screens the breakpoint stands for by itself: *md (481
   to 768 px)* are the screens wider than the next narrower breakpoint, up
   to its own width.

Applies to
   Which screens the line is for, counted from the breakpoint:

   .. list-table::
      :header-rows: 1
      :widths: 24 76

      * - Choice
        - With *md (481 to 768 px)*
      * - **and lower**
        - Screens of the breakpoint and all narrower ones: up to 768
          pixels. This is what a new line starts with.
      * - **and above**
        - Screens of the breakpoint and all wider ones: from 481 pixels.
      * - **only**
        - Screens of the breakpoint alone: 481 to 768 pixels.

Width, Height, Aspect ratio
   What differs on these screens. Leave empty what stays the same. With
   another aspect ratio, the image is cut differently there, for example
   square on phones and upright on desktops.

A breakpoint can have one line for each of the three choices. Where several
lines apply to a screen, the most exact one counts: a line with *only*
first, then *and lower*, the narrowest breakpoint first, then *and above*,
the widest breakpoint first. On screens no line applies to, the image has
the size from the fields at the top.

Without such lines the image is still delivered in smaller files to smaller
screens. Add them when the image takes up another share of the screen
there, or needs another cut.


Changing and deleting
---------------------

A change to a size set applies to every plugin that uses it. It can take a
minute until pages show it.

Before deleting a size set, look at the **Used by** column. Plugins that
used a deleted size set show their image as it was uploaded, until someone
chooses another size set for them.


Tips
----

* Add a size set for a kind of place, not for a single image: one *Team
  photo* for all team photos keeps them the same shape.
* Images are never enlarged. A size set of 1200 pixels shows a 900 pixel
  image at 900.
* When a size set cuts images, set the **subject location** of the image in
  the media library, so that the important part is kept. See
  :doc:`content/responsive_image`.
