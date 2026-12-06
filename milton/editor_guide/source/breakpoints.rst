Breakpoints
===========

A breakpoint is a named screen width, such as *md* for screens up to 768
pixels. Wherever you say what should be different on smaller screens, you
choose a breakpoint: in the :doc:`rules for smaller screens <responsive>` of
a plugin, in the *Responsive rules* of a :doc:`slider <content/slider>`
and in the sizes of a :doc:`size set <sizes>`.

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

* Every plugin's form has a new section for it, between the sections of the
  next wider and the next narrower breakpoint.
* It can be chosen in the *Responsive rules* of a slider.
* It can be chosen for a size of a size set.

A rule for your breakpoint fits in with the rules for the others. Say a row
has three columns on screens up to 1024 pixels and one column on screens up
to 480 pixels. A rule for two columns on your breakpoint of 900 pixels then
applies from 900 pixels down to 481, and the row has one column below that
as before.


Changing and deleting
---------------------

You can change the width of a breakpoint you added. Everything that was set
for the breakpoint follows: a slider that shows one slide on screens up to
900 pixels then does so on screens up to the new width.

Before deleting a breakpoint, look at the **Used by** column. Deleting a
breakpoint also deletes the lines for it in sliders and size sets; the
administration lists them and asks you to confirm. Rules that plugins have
for the breakpoint no longer apply.


Tips
----

* Use the breakpoints of the site where you can. They are the widths at
  which the design of the site changes anyway.
* Add a breakpoint for a width at which something really breaks: a line of
  logos that no longer fits, a slider that shows half a slide.
* Name a breakpoint after the screens it is for, not after its width. The
  width may change later; the name cannot.
