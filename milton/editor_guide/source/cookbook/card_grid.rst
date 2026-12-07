A grid of cards
===============

Several cards in lines of three: for news, team members, services.

.. figure:: ../images/cookbook/card_grid.png
   :alt: Six cards in two lines of three
   :width: 100%

Structure
---------

::

   Section
   └── Row (3 columns)
       ├── Column
       │   └── Card
       │       └── Text
       ├── Column
       │   └── Card
       │       └── Text
       ├── Column
       │   └── Card
       │       └── Text
       └── … one column per card

Steps
-----

1. Add a **Section**.
2. Inside the section, add a **Row** with Number of columns **3**.
3. Add a **Column** for each card. Leave their fields empty. The row starts
   a new line after every third column by itself.
4. Inside each column, add a **Card**:

   * choose an image and the same *Size set* for all cards,
   * add a link if the card should lead somewhere.

5. Inside each card, add the text.

Result
------

Lines of three cards. To add a card later, add another column with a card
at the end; the grid continues.

For smaller screens
-------------------

Three cards side by side are tight on a tablet. Open the row's form and add
two responsive rules, see :doc:`../responsive`:

* **lg**, **and lower**: Number of columns **2**
* **sm**, **and lower**: Number of columns **1**

Variations
----------

* **Larger cards:** use 2 columns.
* **A compact grid** of portraits or logos: use 4 or 6 columns.
