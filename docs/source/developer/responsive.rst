Responsive rules
================

An editor sets a plugin up for large screens. Below the plugin's own fields,
the form then has one section per breakpoint, "Screens up to 768 px (md)" and
so on, where the plugin's layout fields can be set again for screens up to
that width.

**Milton stores the rules and renders them as classes. For the site's own
breakpoints it ships no CSS: the media queries are the project's.** Only for
breakpoints that editors add, which the project's CSS cannot know, milton
writes the CSS of each rule into the page, see :ref:`responsive-generated-css`.

.. contents:: On this page
   :local:
   :depth: 1


How rules build on each other
-----------------------------

The model is desktop first. A field left empty in a breakpoint's section
keeps the value from larger screens, so a rule for ``lg`` also applies on
``md`` and ``sm`` screens until one of them sets the field again.

With the default breakpoints, a row with four columns, two columns on ``lg``
and one column on ``sm`` gives:

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Screen width
     - Rule that applies
     - Columns
   * - wider than 1024px
     - the row's own value
     - 4
   * - 769px to 1024px
     - ``lg``
     - 2
   * - 481px to 768px
     - ``lg`` (``md`` is empty)
     - 2
   * - up to 480px
     - ``sm``
     - 1

The breakpoints are those of :ref:`MILTON_BREAKPOINTS
<setting-breakpoints>` and those editors added, see
:ref:`responsive-breakpoints`.


Which fields can have rules
---------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Plugin
     - Fields that can differ per breakpoint
   * - Row
     - Number of columns, gap, justify, align, reverse order
   * - Column
     - Width, offset, justify, align
   * - Flex layout
     - Direction, gap, justify, align, wrap
   * - Hero
     - Full height
   * - Picture overlay
     - Position
   * - **Every plugin**
     - Visibility: hide on these screens, or show only on these screens

Plugins that only have the visibility rule get a single "Responsive rules"
section with one field per breakpoint. A section is collapsed until it holds
a rule.

What a slider does differently on some screens is set in its own table,
:ref:`"Responsive rules" <plugins-slider-rules>`, because it is passed to
the slider script and not rendered as classes. The slider's visibility rule
is in a section called "Visibility" instead.


How rules are stored
--------------------

The rules are JSON in the plugin's ``responsive`` field, keyed by breakpoint
name:

.. code-block:: python

   row.responsive
   # {"lg": {"columns": 2, "gap": "md"}, "sm": {"columns": 1, "visibility": "hidden"}}

   row.get_responsive_rules()
   # [(<Breakpoint: Up to 1024 px (lg)>, {...}), (<Breakpoint: Up to 480 px (sm)>, {...})]
   # widest first

   row.has_responsive_rule("columns")
   # True

Rules can be set in code like any other field, for example with
``cms.api.add_plugin(..., responsive={"md": {"columns": 2}})``.

When a plugin is saved through its form, the rules are validated like the
plugin's own values: milton applies them one breakpoint after the other,
widest first, and runs the model's ``clean()`` on each result. A rule can
therefore not ask for more columns than the grid has, and a column's rule
for its width is checked together with the offset that applies on that
screen.


The classes
-----------

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - Class
     - Meaning
   * - ``milton-row--md-columns-2``
     - ``<block>--<breakpoint>-<modifier>``: the modifier, named exactly as
       in milton's own classes, on screens up to the breakpoint.
   * - ``milton-row--md-no-reverse``, ``milton-flex--md-no-wrap``,
       ``milton-hero--md-no-full-height``
     - A yes/no field that a rule switches off.
   * - ``milton-flex--md-column``,
       ``milton-picture-overlay--sm-bottom-center``
     - A flex direction and an overlay position are modifiers by
       themselves, as in milton's own classes.
   * - ``milton-column--md-offset-0``
     - A number field set to zero, here to remove an offset.
   * - ``milton-hidden--md``
     - Hidden on screens up to the breakpoint.
   * - ``milton-only--md``
     - Shown only on screens up to the breakpoint, so hidden on wider ones.

The visibility classes are shared by all plugins. On an element, the rule
classes follow milton's own classes, widest breakpoint first:

.. code-block:: html

   <div class="milton-row milton-row--columns-4 milton-row--keep-columns
               milton-row--lg-columns-2 milton-row--lg-gap-md milton-row--sm-columns-1">


Writing the CSS
---------------

For every class an editor can produce, the project needs a rule inside a
media query. What each rule does is what milton's own class of the same name
does; ``frontend/src/styles`` in milton's repository is the reference.

.. code-block:: css

   /* Widest breakpoint first, so the rule for the narrower screen wins. */
   @media (width <= 1024px) {
     .milton-hidden--lg { display: none !important; }
     .milton-row--lg-columns-2 {
       grid-auto-flow: row;
       grid-template-columns: repeat(2, minmax(0, 1fr));
     }
   }
   @media (width > 1024px) {
     .milton-only--lg { display: none !important; }
   }

   @media (width <= 480px) {
     .milton-hidden--sm { display: none !important; }
     .milton-row--sm-columns-1 {
       grid-auto-flow: row;
       grid-template-columns: repeat(1, minmax(0, 1fr));
     }
   }
   @media (width > 480px) {
     .milton-only--sm { display: none !important; }
   }

Three things to get right:

Order
   Write the breakpoints widest first. All rule classes have the same
   specificity, so where two apply to a screen, the later one in the file
   wins, and that has to be the one for the narrower breakpoint.

After milton's stylesheet
   Load the project's CSS after ``milton.css``, or a rule class loses
   against milton's own class of the same specificity.

``!important`` for visibility
   Some of milton's own ``display`` rules are more specific than a single
   class, so the two visibility classes need ``!important``.


A complete starting point
~~~~~~~~~~~~~~~~~~~~~~~~~

``tests/static/demo/rules.scss`` in milton's repository covers every class
milton can render, for the default breakpoints, and is what the demo project
uses. It is a loop over a map of breakpoints:

.. code-block:: scss

   // Widest first.
   $breakpoints: (
     "xl": 1440px,
     "lg": 1024px,
     "md": 768px,
     "sm": 480px,
   );

   @each $name, $width in $breakpoints {
     @media (width <= #{$width}) {
       .milton-hidden--#{$name} {
         display: none !important;
       }

       @for $count from 1 through 12 {
         .milton-row--#{$name}-columns-#{$count} {
           grid-auto-flow: row;
           grid-template-columns: repeat(#{$count}, minmax(0, 1fr));
         }
       }

       // … every other rule class
     }

     @media (width > #{$width}) {
       .milton-only--#{$name} {
         display: none !important;
       }
     }
   }

Copy the file into the project, keep its ``$breakpoints`` in step with
``MILTON_BREAKPOINTS`` and trim what the site does not use: compiled for
four breakpoints, all of it is about 27 kB before compression.

.. note::

   Media queries cannot read custom properties, which is why milton cannot
   ship one stylesheet that follows the project's breakpoint widths. For the
   site's own breakpoints the CSS stays with the project, next to the rest
   of its responsive design.


.. _responsive-breakpoints:

Breakpoints
-----------

Every breakpoint is a row of ``milton.models.Breakpoint``: a name, a width
and a mark that says whose it is.

.. list-table::
   :header-rows: 1
   :widths: 26 37 37

   * -
     - The site's own
     - Added by editors
   * - Defined
     - In :ref:`MILTON_BREAKPOINTS <setting-breakpoints>`, under version
       control.
     - In the admin, under "Breakpoints".
   * - In the admin
     - Listed, and can be looked at. Cannot be changed or deleted, by
       anyone.
     - Changed and deleted by anyone with the model's permissions. The name
       is fixed once it is saved.
   * - Touched by the sync
     - Yes: the settings are the truth for them.
     - Never.
   * - CSS for their rules
     - The project's, as described above.
     - Written into the page by milton, see
       :ref:`responsive-generated-css`.

**The sync.** ``milton.breakpoints.sync_breakpoints()`` compares the rows
with the setting and writes what differs. It runs

* after ``migrate``,
* on the first request each process serves, and so after every restart or
  deployment,
* whenever all breakpoints are read for a form or the admin and the rows
  differ from the setting.

It is safe to run at any time and from several processes at once, and it
does nothing when the rows are in sync. It finds a row **by name** and
updates it in place. It never deletes a row and never makes a second one
for a name, so nothing that points at a breakpoint is ever cut loose: a
slider's rules and the sizes of a size set point at the row with a foreign
key, a plugin's responsive rules by name. What each change to the setting
does is listed under :ref:`MILTON_BREAKPOINTS <setting-breakpoints>`.

The sync is not run in ``AppConfig.ready()``: Django discourages queries
there, and they fail while the database is not migrated yet.

**Rendering costs no query** for a plugin whose rules are all for the
site's own breakpoints: their names and widths are read from the setting.
A plugin with a rule for an editors' breakpoint costs one.

**What an editors' breakpoint does.** It is offered wherever the site's own
are:

* In a slider's "Responsive rules" and in the sizes of a size set it works
  at once, because both only need the width.
* In the responsive rules of a plugin it gets a section like every other
  breakpoint, and its rules are rendered as classes like every other:
  ``milton-row--tablet-columns-2``. The project's CSS has no media query
  for these, so milton writes the CSS of each such rule into the page.

**Deleting** a breakpoint in the admin deletes the slider rules and sizes
that point at it; Django's confirmation page lists them. Responsive rules
stored under its name are ignored from then on. The list in the admin
shows how many plugins use each breakpoint.

To keep breakpoints out of the admin, unregister the model in one of the
site's own ``admin.py``:

.. code-block:: python

   from django.contrib import admin
   from milton.models import Breakpoint

   admin.site.unregister(Breakpoint)


.. _responsive-generated-css:

CSS for the editors' breakpoints
--------------------------------

A row with four columns, three on the site's ``lg``, two on an editors'
``tablet`` (900px) and one on the site's ``sm`` is rendered as:

.. code-block:: html
   :force:

   <head>
     …
     <style>@media (480px < width <= 900px){.milton-rules-4d562224.milton-row{grid-auto-flow: row; grid-template-columns: repeat(2, minmax(0, 1fr))}}</style>
   </head>
   …
   <div class="milton-row milton-row--columns-4 milton-row--keep-columns
               milton-row--lg-columns-3 milton-row--tablet-columns-2
               milton-row--sm-columns-1 milton-rules-4d562224">

Only the ``tablet`` rule got CSS. The rules for ``lg`` and ``sm`` are
classes, as always, and the project's media queries carry them out.

Where it is written
   Into the page's sekizai block ``css``, the one milton's stylesheet is
   added to. The project needs nothing but the ``{% render_block "css" %}``
   it has already, and plugin templates need no change. django CMS keeps
   the block with a cached placeholder, and adds it to the page when a
   plugin is rendered again after an edit.

Which rules
   The rules a plugin has on breakpoints that are not the site's own, and
   nothing else. A plugin without such rules gets no ``<style>`` and no
   extra class, and costs no query.

What a rule does
   What milton's own class of the same name does: the declarations are the
   ones in ``milton.css``, and a test compares the two.

Two classes
   Every selector is ``.milton-rules-<id>.<block class>``. Two classes win
   over the single class the project's CSS has for a wider breakpoint,
   wherever the two are loaded. In the example, ``lg`` also applies below
   900px and loses there.

Where a rule ends
   At the next narrower breakpoint with a rule for the **same field**, here
   ``sm``: below 480px the generated rule no longer applies and the
   project's ``milton-row--sm-columns-1`` does. Without a narrower rule
   for the field, the media query is ``(width <= 900px)`` and the rule
   holds down to the smallest screen, as rules do.

The scope
   ``milton-rules-<id>`` is made from the CSS itself. Plugins with the
   same rules share one ``<style>``. After an edit a plugin gets another
   scope, so CSS the open page still has from before matches nothing.

Visibility
   "Hide on these screens" and "Show only on these screens" are written
   the same way, as ``display: none !important`` inside ``(width <= 900px)``
   or ``(width > 900px)``.

Two things follow from this for the project:

* Keep the project's selectors for rule classes at one class, as in the
  starting point above, or raise both sides together.
* When an editors' breakpoint is taken into ``MILTON_BREAKPOINTS``, it
  becomes the site's and milton stops writing CSS for it. Add its media
  queries to the project's CSS in the same deployment.

A plugin of your own tells milton what its rules do in ``get_rule_styles``,
see :ref:`extending-responsive`. Without that, a rule on an editors'
breakpoint is a class and nothing more.


Things to know
--------------

* A row with a rule for its number of columns no longer stacks below 640px
  by itself: it gets the ``keep-columns`` modifier, and the rules say what
  happens on small screens. See :ref:`styling-stacking`.
* Rules build on each other for *every* field. A column that is two tracks
  wide on ``lg`` is still two tracks wide on ``sm``, also when the row only
  has one column there, unless a rule for ``sm`` sets its width back.
* Rules stored for a breakpoint that no longer exists are ignored, and
  dropped when the plugin is next saved. A breakpoint that is only removed
  from the setting still exists: it becomes the editors'.
* Unknown field names inside a rule are ignored.
* Plugin forms have no responsive rules while there are no breakpoints at
  all: ``MILTON_BREAKPOINTS = {}`` from the start, and none added.

To give a plugin of your own responsive rules, see
:ref:`extending-responsive`.
