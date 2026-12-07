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
3. Open the row's form again, open **Responsive rules** at the bottom and
   add two rules:

   * **lg**, **and lower**: Number of columns **2**.
   * **sm**, **and lower**: Number of columns **1**.

4. Save.

The breakpoints in your site's forms may differ from these. Choose the one
for tablets and the one for phones.

Result
------

The row rearranges its columns as the screen gets narrower. Up to 1024 px
it has two columns. Up to 480 px both rules apply, and the one for fewer
screens, *sm and lower*, counts: one column.

Variations
----------

* **A smaller gap on phones:** add the setting *Gap* to the rule for *sm
  and lower*.
* **A larger gap on wide screens:** add a rule **xl**, **and above** with
  the setting *Gap*.
* **One column standing out:** to let the first column fill a whole line on
  tablets, open **its** form and add the rules *lg and lower* with Width
  **2** and *sm and lower* with Width **1**, where the row only has one
  column.

See :doc:`../responsive` for how the rules work.
