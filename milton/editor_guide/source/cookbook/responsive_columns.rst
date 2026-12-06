Columns that adapt to the screen
================================

Four columns on a large screen, two on a tablet, one on a phone.

.. figure:: ../images/responsive/wide.png
   :alt: Four columns side by side
   :width: 100%

   Large screens: four columns.

.. figure:: ../images/responsive/medium.png
   :alt: Two lines of two columns
   :width: 70%

   Tablets: two columns.

.. figure:: ../images/responsive/narrow.png
   :alt: Four columns below each other
   :width: 40%

   Phones: one column.

Structure
---------

::

   Section
   └── Row (4 columns)
       ├── Column
       ├── Column
       ├── Column
       └── Column

Steps
-----

1. Add a **Section** and inside it a **Row** with Number of columns **4**.
2. Add four **Columns** with your content.
3. Open the row's form again and scroll to the sections for smaller
   screens:

   * Open **Screens up to 1024 px** and set Number of columns to **2**.
   * Open **Screens up to 480 px** and set Number of columns to **1**.

4. Save.

The screen widths in your site's forms may differ from these. Choose the
one for tablets and the one for phones.

Result
------

The row rearranges its columns as the screen gets narrower. The section in
between, for screens up to 768 px, stays empty: it takes over the two
columns from the rule above it.

Variations
----------

* **A smaller gap on phones:** set *Gap* in the section for the smallest
  screens.
* **One column standing out:** to let the first column fill a whole line on
  tablets, open **its** form and set Width **2** in the section for screens
  up to 1024 px, and Width **1** in the section for screens up to 480 px,
  where the row only has one column.

See :doc:`../responsive` for how the rules work.
