Flex layout
===========

A flex layout lines up the plugins inside it, in a line or below each other,
with even spacing. Use it for small arrangements that are not columns: two
buttons side by side, a logo beside a text, a few items spread over the
width.

.. figure:: ../images/flex/example.png
   :alt: Three items in a line with space between them, and three items centred below each other
   :width: 100%

   Above: direction *Row*, justified with *Space between*. Below: direction
   *Column*, aligned to the centre.


Row or flex layout?
-------------------

Use a :doc:`row <row>` when the page is divided into columns of defined
widths. Use a flex layout when the items should simply be as wide as their
content and sit next to each other.


The form
--------

.. figure:: ../images/flex/form.png
   :alt: The form of the Flex layout plugin
   :width: 100%

Label
   A name for the structure board, see :doc:`../basics`.

Direction
   *Row* places the items side by side, *Column* below each other. The
   *reversed* variants show them from last to first.

Gap
   The space between the items. Leave empty for the standard gap.

Wrap
   Lets items continue on a new line when they do not fit in one. Without
   it, they are squeezed into a single line.

Width
   *Full width* makes the layout as wide as the space it is in. *Fit
   content* makes it only as wide as its items.

Justify content
   How the items are distributed **along** the direction: gathered at the
   start, centre or end, or spread out with *Space between*, *Space around*
   or *Space evenly*.

Align items
   Where the items sit **across** the direction. In a row this is the
   vertical position, in a column the horizontal one.

Advanced settings
   Tag type and Attributes, see :doc:`../basics`.

Responsive rules
   Another direction, gap, wrap or alignment on some screens, see
   :doc:`../responsive`.


What goes inside
----------------

Any plugins. Each one is an item of the layout.


Tips
----

* A line of buttons that should be below each other on phones: direction
  *Row*, and a rule for the narrowest breakpoint *and lower* with the
  direction *Column*. See :doc:`../responsive`.
