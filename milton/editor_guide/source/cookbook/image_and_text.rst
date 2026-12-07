Image beside text
===================

A text with an image to its right. On phones, the image is shown above
the text.

.. figure:: ../images/cookbook/image_and_text.png
   :alt: A text on the left and an image on the right
   :width: 100%

   On a large screen.

.. figure:: ../images/cookbook/image_and_text_phone.png
   :alt: The image above the text
   :width: 40%

   On a phone.

Structure
---------

::

   Section
   └── Row (reverse order, align items: center)
       ├── Column
       │   └── Responsive image
       └── Column
           └── Text

Steps
-----

1. Add a **Section** and inside it a **Row**:

   * Align items: **Center**, so that a short text is centred beside a tall
     image
   * Reverse order: **ticked**

2. Add two **Columns**: the first with the **Responsive image**, the second with the
   text. Because the row is reversed, the image stands on the right.
3. For phones, open the row's form again. Under **Responsive rules**, add a
   rule for the narrowest breakpoint, **and lower**, with two settings:

   * Number of columns: **1**
   * Reverse order: **No**

Result
------

Text on the left and image on the right on large screens. On phones they
are below each other in the order of the structure board: the image
first, then the text.

Why it is built this way
------------------------

On a phone, where the columns are below each other, they always appear in
the order they have in the structure board. So put first what should be on
top on phones, and use *Reverse order* to change the order on large
screens.

Variations
----------

* **Image on the left:** leave *Reverse order* unticked. Then no rule for
  the order is needed.
* **Alternating blocks:** repeat the row for each block, with *Reverse
  order* ticked on every second one. On phones, every block then starts
  with its image.
* **A wider text:** give the row 12 columns, the image's column the width
  5 and the text's column the width 7. Give both columns a rule for the
  narrowest breakpoint, **and lower**, with the width 1.
