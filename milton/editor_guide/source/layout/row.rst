Row
===

A row places things side by side. The plugins inside it are its
:doc:`columns <column>`.

.. figure:: ../images/row/example.png
   :alt: A row with two columns above a row with three columns
   :width: 100%

   Two rows: one with two columns and a large gap, one with three columns.


On the page
-----------

A row divides its width among its columns. There are two ways to use it:

Without a number of columns
   Every column gets an equal share. Two columns are halves, three are
   thirds. This is all a simple layout needs.

With a number of columns
   The row is divided into that many equal tracks, and each column can be
   given a width in tracks. With 12, a column of width 8 beside one of
   width 4 gives two thirds and one third. Columns that do not fit in a line
   continue on the next line.

On phones, the columns of a row are placed below each other, so that
content does not become too narrow. You can change this, see below and
:doc:`../responsive`.


The form
--------

.. figure:: ../images/row/form.png
   :alt: The form of the Row plugin
   :width: 100%

Label
   A name for the structure board, see :doc:`../basics`.

Theme
   Only shown if your site offers themes for rows.

Number of columns
   How many tracks the row is divided into. Leave empty to give every
   column an equal share.

Gap
   The space between the columns. Leave empty for the standard gap, or
   choose *None*, *Small*, *Medium*, *Large* or *Extra large*.

Justify items
   Where the content sits **horizontally** within each column: at the
   start, in the centre or at the end. *Stretch* makes it fill the column.

Align items
   Where the columns sit **vertically** when they are not equally tall: at
   the top (*Start*), in the middle (*Center*) or at the bottom (*End*).
   With *Stretch*, all columns become as tall as the tallest.

Reverse order
   Shows the columns from last to first. Useful when the order on large
   screens should differ from the order on phones, see
   :doc:`../cookbook/image_and_text`.

Keep columns on mobile
   Keeps the columns side by side on phones. Tick this for rows of small
   things, such as logos or icons, that fit beside each other on any
   screen.

Advanced settings
   Tag type and Attributes, see :doc:`../basics`.

Responsive rules
   Another number of columns, gap, alignment or order on some screens, see
   :doc:`../responsive`.


What goes inside
----------------

:doc:`Columns <column>`. Add one column for each block that should stand
side by side.


Tips
----

* For "two columns on tablets, one on phones", add two responsive rules
  with the number of columns: one for tablets *and lower*, one for phones
  *and lower*. See :doc:`../cookbook/responsive_columns`.
* A row with a number of columns can hold more columns than fit in a line.
  Twelve cards in a row of 3 columns form four lines.
