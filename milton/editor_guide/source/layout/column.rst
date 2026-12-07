Column
======

A column is one of the blocks a :doc:`row <row>` places side by side. It
holds the content. Columns can only be added inside a row.

.. figure:: ../images/column/example.png
   :alt: A wide column beside a narrow one, and below a single column that starts in the middle
   :width: 100%

   A row of 12 with a column of width 8 and one of width 4. Below it, a
   column of width 6 with an offset of 3, which centres it.


On the page
-----------

Without further settings, a column is one share of its row. In a row with a
**number of columns**, it can be made wider and moved:

Width
   How many of the row's tracks the column covers.

Offset
   How many tracks stay empty before the column.

The plugins inside a column are placed below each other.


The form
--------

.. figure:: ../images/column/form.png
   :alt: The form of the Column plugin, with a responsive rule for md and lower
   :width: 100%

   A centred column of width 6 with an offset of 3. Its rule gives it the
   full width of 12 and no offset on screens up to 768 pixels.

Label
   A name for the structure board, see :doc:`../basics`.

Theme
   Only shown if your site offers themes for columns.

Width
   The number of tracks the column covers. Leave empty for one.

Offset
   The number of tracks to leave empty before the column. Width and offset
   together cannot be more than the row has; the form tells you if they
   are.

Justify content
   Where the content sits **vertically** when the column is taller than its
   content: at the top (*Start*), in the middle or at the bottom. *Space
   between* pushes the first plugin to the top and the last to the bottom,
   which lines up buttons at the bottom of columns whose texts are of
   different length.

Align items
   Where the content sits **horizontally**: at the start, in the centre or
   at the end.

Advanced settings
   Tag type and Attributes, see :doc:`../basics`.

Responsive rules
   Another width, offset or alignment on some screens, see
   :doc:`../responsive`. The form checks width and offset together on
   every screen, with the values that apply there.


What goes inside
----------------

Any content: text, images, cards, collapsibles, sliders. A column can also
hold another row, for a layout within a layout.


Tips
----

* The structure board shows width and offset next to the column, so you see
  the layout without opening the forms.
* Widths in one line should add up to the row's number of columns. With
  less, space stays empty at the end; with more, the last column moves to
  the next line.
* A width set for large screens also applies on smaller screens. When a
  rule gives the row fewer columns there, give the column a rule with
  another width for the same screens as well, see :doc:`../responsive`.
