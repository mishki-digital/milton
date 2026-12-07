Rules for smaller screens
=========================

A layout that works on a large screen is often too tight on a tablet or a
phone: four columns become unreadably narrow, a line of buttons no longer
fits. With **rules for smaller screens** you say what a plugin should do
differently there.

.. figure:: images/responsive/wide.png
   :alt: Four columns side by side
   :width: 100%

   A row on a large screen: four columns.

.. figure:: images/responsive/medium.png
   :alt: The same four columns in two lines of two
   :width: 70%

   The same row on a tablet: a rule sets two columns.

.. figure:: images/responsive/narrow.png
   :alt: The same four columns below each other
   :width: 40%

   And on a phone: a rule sets one column.


How it works
------------

1. **Set the plugin up for large screens first**, with the fields at the
   top of its form.
2. At the bottom of the form are sections named after screen widths, such
   as *Screens up to 1024 px (lg)* and *Screens up to 480 px (sm)*. Click a
   title to open the section.
3. In a section, fill in **only what should be different** on screens up to
   that width. Leave everything else empty.

.. figure:: images/responsive/form.png
   :alt: The form of a row with the section for screens up to 1024 px open
   :width: 100%

   The form of the row above. The section for screens up to 1024 px sets
   two columns and a smaller gap.

Which screen widths there are depends on your site. Typical ones are a
small desktop or tablet in landscape, a tablet in portrait and a phone.


Rules build on each other
-------------------------

A rule applies to screens **up to** its width, so a rule for tablets also
applies on phones, until a section for a smaller screen says something
else. Empty fields show *As on larger screens* for this reason.

For the row above:

.. list-table::
   :header-rows: 1
   :widths: 46 24 30

   * - Where it is set
     - Columns
     - Applies on
   * - The row's own field
     - 4
     - large screens
   * - Screens up to 1024 px
     - 2
     - tablets, and phones too
   * - Screens up to 768 px
     - *(empty)*
     - still 2
   * - Screens up to 480 px
     - 1
     - phones

You therefore only fill in the sections where something changes.

A section that contains a rule is shown open when you edit the plugin
again, so you see at once where rules are set. To remove a rule, empty its
field.


What can be changed
-------------------

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Plugin
     - Fields you can set again for smaller screens
   * - :doc:`Row <layout/row>`
     - Number of columns, gap, justify items, align items, reverse order
   * - :doc:`Column <layout/column>`
     - Width, offset, justify content, align items
   * - :doc:`Flex layout <layout/flex>`
     - Direction, gap, justify content, align items, wrap
   * - :doc:`Hero <content/hero>`
     - Full height
   * - :doc:`Responsive image overlay <content/responsive_image>`
     - Position
   * - **Every plugin**
     - Visibility

Yes/no fields have three choices in these sections: *As on larger
screens*, *Yes* and *No*.


Hiding and showing
------------------

Every plugin has a **Visibility** rule for each screen width:

Hide on these screens
   The plugin is not shown on screens up to this width. Use it for things
   that are in the way on a phone, such as a large decorative image.

Show only on these screens
   The plugin is shown on screens up to this width and **hidden on larger
   ones**. Use it for something made for small screens only, such as a
   divider between columns that stand below each other on phones.

Plugins that have no other rules, such as an image or a divider, have a
single section *Responsive rules* with one visibility field per screen
width.

To show different content on large and small screens, add both versions:
hide one on small screens, and show the other only there.

.. note::

   A hidden plugin is still part of the page. It is only not displayed.
   Do not use hiding for content that visitors should not get at all.


Rows and their columns
----------------------

Rows have a behaviour of their own: on phones, the columns of a row are
placed below each other without any rule. This stops once you set a rule
for the row's **number of columns**. From then on, your rules decide, also
on phones. If the row should have one column there, add that as a rule for
the smallest screen width.

When a rule gives a row fewer columns, check the **width** of its columns
as well. A column that is 6 tracks wide in a row of 12 is still 6 wide when
a rule gives the row 2 columns, which does not fit. Set the column's width
for that screen width too, for example to 1.

The form checks your rules like the fields at the top: a rule cannot ask
for more columns than a row can have, and a column's width and offset must
fit together on every screen.


Sliders
-------

A slider has a table of its own, *Responsive rules*, for what it does
differently on some screens: the number of slides per view, the space
between them, whether its buttons are shown and more. See
:doc:`content/slider`. Its visibility on each screen is in the section
*Visibility* of its form.


Other screen widths
-------------------

The screen widths of the sections are the breakpoints of your site. If
something needs an exception at a width in between, a breakpoint can be
added for it. See :doc:`breakpoints`.


Checking the result
-------------------

Look at the page in the widths you set rules for. Make the browser window
narrower, or use your browser's view for testing screen sizes, and watch
the layout change as you pass each width.
