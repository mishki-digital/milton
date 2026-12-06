A wide and a narrow column
==========================

A main area with a narrower column beside it, for example a text with a
box of contact details.

.. figure:: ../images/cookbook/asymmetric.png
   :alt: A wide column beside a narrow one
   :width: 100%

Structure
---------

::

   Section
   └── Row (12 columns, gap: large)
       ├── Column (width 8)
       │   └── (main content)
       └── Column (width 4)
           └── (side content)

Steps
-----

1. Add a **Section**.
2. Inside the section, add a **Row**:

   * Number of columns: **12**
   * Gap: **Large**

3. Add the first **Column** with Width **8**.
4. Add the second **Column** with Width **4**.
5. Add your content inside each column.

Result
------

Two thirds and one third. On phones, the narrow column moves below the wide
one.

Variations
----------

The widths of the columns in one line add up to the row's number of
columns. With 12:

* **9 + 3:** a very wide main area with a narrow aside
* **6 + 6:** equal halves
* **3 + 6 + 3:** three columns with a wide one in the middle
* **A single column of width 8 with offset 2:** one centred column that is
  narrower than the page, for text that should not run across the full
  width

.. tip::

   12 is a practical number of columns because it divides into halves,
   thirds, quarters and sixths.
