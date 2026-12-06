Two columns
===========

Two blocks of content side by side, each half as wide as the page's
content.

.. figure:: ../images/cookbook/two_columns.png
   :alt: Two columns of equal width
   :width: 100%

Structure
---------

::

   Section
   └── Row
       ├── Column
       │   └── (your content)
       └── Column
           └── (your content)

Steps
-----

1. Add a **Section**.
2. Inside the section, add a **Row**. Leave *Number of columns* empty.
3. Inside the row, add two **Columns**. Leave their fields empty.
4. Add your content inside each column.

Result
------

Two columns of equal width with the standard gap between them. On phones,
the second column moves below the first.

Variations
----------

* **Three or four columns:** add more columns to the row. Each one gets an
  equal share.
* **More space between the columns:** set the row's *Gap* to *Large*.
* **Content centred vertically,** for example a short text beside a tall
  picture: set the row's *Align items* to *Center*.
