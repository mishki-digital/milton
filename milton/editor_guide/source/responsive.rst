Responsive rules
================

A layout that works on a large screen is often too tight on a tablet or a
phone: four columns become unreadably narrow, a line of buttons no longer
fits. With **responsive rules** you say what a plugin should do differently
on some screens.

.. figure:: images/responsive/wide.png
   :alt: Four columns side by side, with wide gaps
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
2. At the bottom of the form is the section *Responsive rules*. It is
   folded while the plugin has no rules; click its title to open it.
3. Choose **Add rule**. A rule has a box of its own, with two choices at
   the top:

   * the **breakpoint**, such as *md (481 to 768 px)*, and
   * **which screens** of it the rule is for: *and lower*, *and above* or
     *only*.

4. Below them, choose the **setting** that should be different on these
   screens and give it its value. Choose **Add setting** for one more.
5. Add a rule for every group of screens where something changes, then
   save.

.. figure:: images/responsive/rules.png
   :alt: Three rules: lg and lower with two columns and a medium gap, sm and lower with one column, xl and above with an extra large gap
   :width: 100%

   The rules of the row above. Up to 1024 pixels it has two columns and a
   medium gap, up to 480 pixels one column. From 1025 pixels on, its gap is
   extra large.

.. figure:: images/responsive/form.png
   :alt: The whole form of the row, with its responsive rules at the bottom
   :width: 100%

   The whole form of the row. Its own fields are for large screens: four
   columns and a large gap.

Only fill in what should be different. Everything a rule does not mention
stays as the fields at the top say.

**Remove rule** takes a rule away, and the cross at the end of a line
removes that setting from its rule. A rule needs at least one setting.


Which screens a rule is for
---------------------------

Every breakpoint stands for a group of screens of its own: those wider than
the next narrower breakpoint, up to its own width. The form shows them
behind its name. Many sites have these breakpoints, and the examples on
this page use them; yours may have others:

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Breakpoint
     - Its own screens
   * - *sm (up to 480 px)*
     - phones
   * - *md (481 to 768 px)*
     - tablets in portrait, large phones
   * - *lg (769 to 1024 px)*
     - tablets in landscape, small laptops
   * - *xl (1025 to 1440 px)*
     - laptops and desktops

The second choice of a rule says which screens it is for, counted from the
breakpoint:

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Choice
     - With *md (481 to 768 px)*
   * - **and lower**
     - Screens of the breakpoint and all narrower ones: up to 768 pixels.
       This is the usual choice: "from tablets down".
   * - **and above**
     - Screens of the breakpoint and all wider ones: from 481 pixels.
   * - **only**
     - Screens of the breakpoint alone: 481 to 768 pixels.

Screens wider than the widest breakpoint are only reached by *and above*.

A new rule starts with a breakpoint and a choice that no other rule has
yet. Two rules for the same screens, such as two for *md and lower*, are
marked and cannot be saved: put their settings into one rule.


When rules overlap
------------------

Rules may be for the same screens. A rule for *lg and lower* also applies
on phones, and so does one for *sm and lower*. Where two rules change the
**same setting** on a screen, the rule for **fewer screens** counts:

* a rule for a breakpoint **only** first,
* then **and lower**, the narrowest breakpoint first,
* then **and above**, the widest breakpoint first.

The order in which you add the rules does not matter. On screens where no
rule changes a setting, the setting stays as the fields at the top say.

For the row above:

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Screens
     - Columns
     - Gap
   * - up to 480 px
     - 1, from *sm and lower*
     - Medium, from *lg and lower*
   * - 481 to 1024 px
     - 2, from *lg and lower*
     - Medium, from *lg and lower*
   * - from 1025 px
     - 4, the row's own field
     - Extra large, from *xl and above*

On phones, both *lg and lower* and *sm and lower* set the number of
columns. *sm and lower* is for fewer screens, so the row has one column
there. The gap is only set by *lg and lower*, so phones keep its medium
gap.

You therefore only add rules where something changes. When you edit the
plugin again, the section *Responsive rules* is open if it holds rules, so
you see at once that there are some.


What can be changed
-------------------

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Plugin
     - Settings a rule can change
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
   * - :doc:`Slider <content/slider>`
     - Slides per view, space between, whether its buttons are shown and
       more
   * - **Every plugin**
     - Visibility

Yes/no settings have the values *Yes* and *No* in a rule.


Hiding and showing
------------------

Every plugin has the setting **Visibility**, with two values:

Hide on these screens
   The plugin is not shown on the screens of the rule. Use it for things
   that are in the way on a phone, such as a large decorative image: *sm
   and lower*, Visibility *Hide on these screens*.

Show only on these screens
   The plugin is shown on the screens of the rule and **hidden on all
   others**. Use it for something made for small screens only, such as a
   divider between columns that stand below each other on phones: *sm and
   lower*, Visibility *Show only on these screens*.

Plugins that have no other settings for rules, such as an image or a
divider, offer the visibility alone.

To show different content on large and small screens, add both versions:
hide one on small screens, and show the other only there.

Rules that show a plugin *only* on some screens count together: with *sm
only* and *lg only*, the plugin is shown on the screens of both and hidden on
the others. A rule that hides a plugin always hides it, whatever the other
rules say.

.. note::

   A hidden plugin is still part of the page. It is only not displayed.
   Do not use hiding for content that visitors should not get at all.


Rows and their columns
----------------------

Rows have a behaviour of their own: on phones, the columns of a row are
placed below each other without any rule. This stops once you add a rule
for the row's **number of columns**. From then on, your rules decide, also
on phones. If the row should have one column there, add that as a rule for
the narrowest breakpoint, *and lower*.

When a rule gives a row fewer columns, check the **width** of its columns
as well. A column that is 6 tracks wide in a row of 12 is still 6 wide when
a rule gives the row 2 columns, which does not fit. Give the column a rule
for the same screens too, for example Width 1.

The form checks your rules like the fields at the top: a rule cannot ask
for more columns than a row can have, and a column's width and offset must
fit together on every screen. If they do not, the form says on which
screens, such as *On screens up to 1024 px*.


Sliders
-------

A slider has responsive rules like every other plugin. Its rules can change
the number of slides per view, the space between them, whether its buttons
are shown and more, and hide the whole slider. See :doc:`content/slider`.


Other screen widths
-------------------

The breakpoints in the rules are those of your site. If something needs an
exception at a width in between, a breakpoint can be added for it. See
:doc:`breakpoints`.


Checking the result
-------------------

Look at the page in the widths you set rules for. Make the browser window
narrower, or use your browser's view for testing screen sizes, and watch
the layout change as you pass each width.
