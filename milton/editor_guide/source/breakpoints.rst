Breakpoints
===========

A breakpoint is a named screen width, such as *md* for screens up to 768
pixels. Wherever you say what should be different on some screens, you
choose a breakpoint: in the :doc:`responsive rules <responsive>` of a
plugin, a :doc:`slider <content/slider>` included, and in the sizes of a
:doc:`size set <sizes>`.

Some breakpoints come with your site. They are part of its design and cannot
be changed. If your site lets you, you can add your own to them, for a
screen width in between at which something needs an exception.

.. figure:: images/breakpoints/list.png
   :alt: The list of breakpoints in the administration
   :width: 100%

   The breakpoints of the site, and one that was added: *tablet*.


Where to find them
------------------

In the administration, open **Breakpoints**. If you do not see this entry,
you do not have the permission to manage breakpoints; ask your site's
administrator.

The list shows every breakpoint, narrowest first:

Name
   The short name of the breakpoint.

Screens up to
   The widest screen the breakpoint applies to.

Belongs to
   *The site* for the breakpoints that come with your site. You can open
   them to look at them, but not change or delete them. *Editors* for the
   ones that were added here.

Used by
   How many plugins have a rule for the breakpoint.


Adding a breakpoint
-------------------

Choose **Add breakpoint**.

.. figure:: images/breakpoints/form.png
   :alt: The form of a breakpoint
   :width: 100%

Name
   A short name in lowercase letters and digits, without spaces: *tablet*,
   *phone2*. Plugins remember their rules by this name, so it cannot be
   changed after saving.

Screens up to
   The widest screen the breakpoint applies to, in pixels. Two breakpoints
   cannot have the same width.

After saving, the breakpoint is offered everywhere the others are, and
works at once:

* It can be chosen in the *Responsive rules* of every plugin, between the
  next wider and the next narrower breakpoint.
* It can be chosen for a size of a size set.

A rule for your breakpoint fits in with the rules for the others. Say a row
has the rules *lg and lower* with three columns and *sm and lower* with one
column. A rule *tablet and lower* with two columns, on your breakpoint of
900 pixels, then counts from 900 pixels down to 481: it is for fewer
screens than the rule for *lg*. Below 481 pixels the rule for *sm* is for
fewer screens still, and the row has one column there as before.

A new breakpoint also changes where the next wider one begins. With
*tablet* at 900 pixels, the own screens of *lg* are 901 to 1024 pixels, so
rules for *lg and above* and *lg only* start at 901 pixels.


Changing and deleting
---------------------

You can change the width of a breakpoint you added. Everything that was set
for the breakpoint follows: a slider that shows one slide on screens up to
900 pixels then does so on screens up to the new width.

Before deleting a breakpoint, look at the **Used by** column. Deleting a
breakpoint also deletes the lines for it in size sets; the administration
lists them and asks you to confirm. Rules that plugins have for the
breakpoint no longer apply, and they are removed from a plugin when you
next save its form.


Tips
----

* Use the breakpoints of the site where you can. They are the widths at
  which the design of the site changes anyway.
* Add a breakpoint for a width at which something really breaks: a line of
  logos that no longer fits, a slider that shows half a slide.
* Name a breakpoint after the screens it is for, not after its width. The
  width may change later; the name cannot.
