Responsive rules
================

An editor sets a plugin up for large screens and then records exceptions:
**rules**. Each rule names a breakpoint, which of its screens it is for, and
one or more settings with another value, such as "md and lower: Number of
columns 2". The last section of every plugin form, "Responsive rules", is
the list of them.

**Milton stores the rules, works out which value applies on which screens
and writes the CSS for it into the page, scoped to the plugin. The project's
CSS needs nothing for the rules**, whether they are for the site's own
breakpoints or for those editors added. For the project's own responsive
styles, ``manage.py milton_scss`` writes the same breakpoints as an SCSS
module, see :ref:`responsive-scss`.

.. contents:: On this page
   :local:
   :depth: 1


What a rule is
--------------

A rule is for a :ref:`breakpoint <responsive-breakpoints>` and one of three
qualifiers, the same words the sizes of a :ref:`size set
<images-admin-size-sets>` use. A breakpoint stands for its **own screens**:
those wider than the next narrower breakpoint, up to its own width. With the
default breakpoints:

.. list-table::
   :header-rows: 1
   :widths: 16 28 28 28

   * - Breakpoint
     - and lower
     - and above
     - only
   * - ``sm`` (480)
     - up to 480px
     - every screen
     - up to 480px
   * - ``md`` (768)
     - up to 768px
     - from 481px
     - 481px to 768px
   * - ``lg`` (1024)
     - up to 1024px
     - from 769px
     - 769px to 1024px
   * - ``xl`` (1440)
     - up to 1440px
     - from 1025px
     - 1025px to 1440px

The own screens are what ``milton.breakpoints.get_bands()`` returns, and
the form names each breakpoint by them: "md (481 to 768 px)". They are
counted among **all** breakpoints, the site's and the editors': an editors'
breakpoint of 900px makes ``lg`` start at 901px.

The breakpoints are those of :ref:`MILTON_BREAKPOINTS
<setting-breakpoints>` and those editors added, see
:ref:`responsive-breakpoints`.


Which rule counts
-----------------

Rules may overlap. Where several rules change the **same setting** on a
screen, the most specific one counts, as
``milton.breakpoints.screens_precedence()`` sorts them:

1. an "only" rule, the one for the fewest screens first,
2. then "and lower", the narrowest breakpoint first,
3. then "and above", the widest breakpoint first.

Each setting is decided on its own, and the order of the rules does not
matter. A setting that no rule changes on a screen keeps the plugin's own
value there. With the default breakpoints, a row with four columns and the
rules "lg and lower: 2 columns", "md and above: 3 columns" and "md only:
4 columns" gives:

.. list-table::
   :header-rows: 1
   :widths: 30 40 30

   * - Screen width
     - Rule that counts
     - Columns
   * - up to 480px
     - lg and lower
     - 2
   * - 481px to 768px
     - md only
     - 4
   * - 769px to 1024px
     - lg and lower, which beats md and above
     - 2
   * - wider than 1024px
     - md and above
     - 3

The visibility is the exception: it is not decided between rules. Every
"Hide on these screens" rule hides its screens. "Show only on these screens"
rules count together: the plugin is hidden on every screen none of them is
for.


What a rule can change
----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Plugin
     - Settings a rule can change
   * - Row
     - Number of columns (1 to ``MILTON_GRID_COLUMNS``), gap, justify,
       align, reverse order
   * - Column
     - Width (1 to the grid's columns), offset (0 to one less), justify,
       align
   * - Flex layout
     - Direction, gap, justify, align, wrap
   * - Hero
     - Full height
   * - Responsive image overlay
     - Position
   * - Slider
     - Slides per view, slides per group, space between, centered slides,
       offsets, speed, loop, navigation, pagination, swiping; see
       :ref:`the slider's rules <plugins-slider-rules>`
   * - **Every plugin**
     - Visibility: hide on these screens, or show only on these screens

A plugin offers what its ``get_rule_settings()`` returns, a list of
``milton.responsive.RuleSetting``: by default one for each of its
``responsive_fields``, then the visibility. A rule of a slider changes the
options of the slider script, not CSS; only its visibility is CSS.


The form
--------

Every plugin form ends with the section "Responsive rules", collapsed while
the plugin has no rules. It is open when the plugin has rules, and when the
form comes back with errors for submitted rules. It has a single field,
"Rules", with the help text "Exceptions for some screens. Where two rules
change the same setting on a screen, the one for fewer screens counts."

The field is edited by the custom element ``<milton-responsive-rules>``
from ``milton-admin.js``:

* **Add rule** adds a box with a select of the breakpoints, widest first, a
  select of the qualifier ("and lower", "and above", "only") and **Remove
  rule**. A new rule takes the first combination of breakpoint and
  qualifier that no rule has yet, and starts with the plugin's first
  setting.
* Below are the rule's settings, one line each: the setting, its value (a
  select for choices and yes/no, a number field for numbers, with a unit
  such as ``px`` where there is one) and a cross to remove it. **Add
  setting** adds a line for a setting the rule does not have yet.
* Two rules for the same breakpoint and qualifier are marked in the element,
  and the form refuses them.

The element keeps the rules as JSON in a textarea, which is what the form
submits. Without JavaScript the textarea is all there is.

The form field is ``milton.responsive.ResponsiveRulesField``, named
``responsive_rules``: the admin refuses a form field named after a model
field that is not editable, such as ``responsive``. It checks each rule and
reports what is wrong with the rule's screens in front:

* ``Unknown breakpoint: tv.``
* ``md and lower: there is another rule for these screens.``
* ``md and lower: Add at least one setting.``
* ``md and lower: Number of columns: enter 12 or less.``

Then milton runs the model's own ``clean()`` on the plugin **as it is on each
stretch of screens**, with the values that count there. A rule can therefore
not ask for more columns than the grid has, and a column's width is checked
together with the offset that applies on the same screens:

* ``On screens up to 1024 px: Offset and width together exceed the 12 grid
  columns.``

Saved rules are sorted, widest breakpoint first, then "and lower", "and
above", "only", and the settings of a rule in the order the plugin offers
them. Rules for breakpoints that no longer exist are not shown and are
dropped when the plugin is saved. Without any breakpoints, the form has no
rules at all.


How rules are stored
--------------------

The rules are a JSON list in the plugin's ``responsive`` field:

.. code-block:: python

   row.responsive
   # [
   #     {"breakpoint": "lg", "applies_to": "lower", "settings": {"columns": 2, "gap": "md"}},
   #     {"breakpoint": "sm", "applies_to": "lower", "settings": {"columns": 1}},
   #     {"breakpoint": "xl", "applies_to": "above", "settings": {"gap": "xl"}},
   # ]

   row.get_responsive_rules()
   # [Rule(breakpoint=<Breakpoint: Up to 1024 px (lg)>, applies_to="lower",
   #       settings={...}, after=None, upto=1024), ...]
   # in the stored order; "after" and "upto" are the screens, in pixels

   row.has_responsive_rule("columns")
   # True

``applies_to`` is ``"lower"``, ``"above"`` or ``"only"``. Rules can be set in
code like any other field, for example with ``cms.api.add_plugin(...,
responsive=[...])``. Rules set in code are not checked as the form checks
them: entries that are malformed, for an unknown breakpoint, or with
settings or values the plugin does not know are ignored when the plugin is
rendered.

Milton 0.2 stored a dict keyed by breakpoint name, ``{"md": {"columns":
2}}``, which always meant "and lower". It is still read that way, and the
migration ``0004_responsive_rule_list`` turns stored dicts into lists. It
also moves the rows of the slider's former ``SliderResponsiveRule`` model
into the slider's list, and then deletes the model. Migrating back keeps the
"and lower" rules only, and of a slider's rules only the visibility.


.. _responsive-generated-css:

The CSS milton writes
---------------------

The row of the example above, with four columns and a large gap, is
rendered as:

.. code-block:: html
   :force:

   <head>
     …
     <style>@media (width <= 480px){.rules-af78b9ba.row{grid-auto-flow: row; grid-template-columns: repeat(1, minmax(0, 1fr))}}@media (480px < width <= 1024px){.rules-af78b9ba.row{grid-auto-flow: row; grid-template-columns: repeat(2, minmax(0, 1fr))}}@media (width <= 1024px){.rules-af78b9ba.row{gap: var(--milton-gap-md, 1rem)}}@media (width > 1024px){.rules-af78b9ba.row{gap: var(--milton-gap-xl, 4rem)}}</style>
   </head>
   …
   <div class="row row-columns-4 row-gap-lg row-keep-columns rules-af78b9ba">

``milton.responsive.build_rule_styles()`` makes it:

Where it is written
   Into the page's sekizai block ``css``, the one milton's stylesheet is
   added to, so it ends up in the ``<head>``. The project needs nothing but
   the ``{% render_block "css" %}`` it has already, and plugin templates
   need no change. django CMS keeps the block with a cached placeholder, and
   adds it to the page when a plugin is rendered again after an edit.

Which plugins
   Every plugin with rules. A plugin without rules gets no ``<style>`` and
   no extra class.

Stretches that do not overlap
   For each setting, the screens are cut where the value that counts
   changes, and every stretch gets a media query of its own. The media
   queries of one setting never overlap, so the most specific rule has its
   way without depending on the order of the CSS. Neighbouring stretches
   with the same value become one media query, here the medium gap up to
   1024px. A rule that covers every screen, such as "sm and above", has no
   media query at all.

What a value does
   What milton's own modifier class of the same value does: the
   declarations are those in ``milton.css``, and a test compares the two.
   The plugin class says what they are in ``get_rule_styles(name,
   value)``, see :ref:`extending-responsive`. Visibility is
   ``display: none !important``.

Two classes
   Every selector is ``.rules-<id>.<block class>``. Two classes win over
   milton's own single modifier classes, wherever the stylesheets are
   loaded, and over a project's single-class selectors.

The scope
   ``rules-<id>`` is a hash of the CSS itself. Plugins with the same rules
   share it and one ``<style>``. After an edit a plugin gets another scope,
   so CSS the open page still has from before matches nothing.

Queries
   Rules that are all "and lower" and for the site's own breakpoints cost no
   query: their names and widths are read from ``MILTON_BREAKPOINTS``. Any
   other rule, for an editors' breakpoint, "and above" or "only", needs the
   own screens of the breakpoints, and the plugin reads all breakpoints once
   for that.


.. _responsive-scss:

The breakpoints in the project's SCSS
-------------------------------------

The site's own styles usually change at the same widths as the editors'
rules. ``manage.py milton_scss`` writes the site's breakpoints as an SCSS
module, so that they are defined once, in the settings:

.. code-block:: console

   python manage.py milton_scss web/static/styles/_milton.scss
   python manage.py milton_scss                    # print it instead
   python manage.py milton_scss --check web/static/styles/_milton.scss

The module has

``$breakpoints``
   ``MILTON_BREAKPOINTS``, narrowest first: ``("sm": 480px, "md": 768px,
   …)``.

``$narrower``
   For each breakpoint, the width of the next narrower one, or ``null``:
   where its own screens begin.

``$grid-columns``
   ``MILTON_GRID_COLUMNS``.

``$gaps``
   The gap sizes, as milton's CSS has them: ``var(--milton-gap-md, 1rem)``
   and so on.

``@mixin screens($name, $applies-to: lower)``
   The screens of a breakpoint, in the media queries the rules use:
   ``lower`` is ``(width <= 768px)``, ``above`` is ``(width > 480px)``, and
   ``only`` is ``(480px < width <= 768px)``. "And above" on the narrowest
   breakpoint is every screen and has no media query. An unknown name or
   qualifier is an error when the SCSS is compiled.

.. code-block:: scss

   @use "sass:map";
   @use "milton";

   .teaser {
     display: flex;

     @include milton.screens("md") {         // md and lower
       flex-direction: column;
     }

     @include milton.screens("xl", above) {  // from 1025px
       gap: map.get(milton.$gaps, "lg");
     }
   }

Run the command again whenever ``MILTON_BREAKPOINTS`` or
``MILTON_GRID_COLUMNS`` change, and commit the file. ``--check`` writes
nothing and fails while the file is missing or out of date, which suits CI.
The file is written with LF line endings on every system, so that the check
gives the same answer everywhere.

The module knows the site's own breakpoints only, from the settings. Those
editors add are in the database and can change at any time. Where an
editors' breakpoint lies between two of the site's, the editors' "and
above" and "only" for the wider one begin at it, and the module's do not.

The module is for the project's own styles. The rules need none of it.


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
   * - In ``milton_scss``
     - Yes.
     - No.

Rules work the same way for both: milton writes the CSS of every rule into
the page.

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
for a name, so nothing that refers to a breakpoint is ever cut loose: the
sizes of a size set point at the row with a foreign key, and responsive
rules, a slider's included, name it. What each change to the setting does
is listed under :ref:`MILTON_BREAKPOINTS <setting-breakpoints>`.

The sync is not run in ``AppConfig.ready()``: Django discourages queries
there, and they fail while the database is not migrated yet.

**What an editors' breakpoint does.** It is offered wherever the site's own
are, in the responsive rules of every plugin and in the sizes of a size set,
and it works at once. It also moves where the next wider breakpoint's own
screens begin, and with them its "and above" and "only".

**Deleting** a breakpoint in the admin deletes the sizes that point at it;
Django's confirmation page lists them. Rules stored under its name are
ignored from then on, and dropped when the plugin is next saved. The list in
the admin shows how many plugins have a rule for each breakpoint, "Used
by"; it reads the rules of all milton plugins once for the whole list.

To keep breakpoints out of the admin, unregister the model in one of the
site's own ``admin.py``:

.. code-block:: python

   from django.contrib import admin
   from milton.models import Breakpoint

   admin.site.unregister(Breakpoint)


Things to know
--------------

* A row with a rule for its number of columns no longer stacks below 640px
  by itself: it gets the ``keep-columns`` modifier, and the rules say what
  happens on small screens. See :ref:`styling-stacking`.
* The rules of one plugin do not change another. A column that is 6 tracks
  wide is still 6 wide where a rule gives its row 2 columns, unless a rule
  of the column sets its width there too.
* Visibility rules add up. Two "Show only on these screens" rules show the
  plugin on the screens of both; a "Hide on these screens" rule hides it
  even there.
* Rules stored for a breakpoint that no longer exists are ignored, and
  dropped when the plugin is next saved. A breakpoint that is only removed
  from the setting still exists: it becomes the editors'.
* Settings and values a plugin does not know are ignored when it is
  rendered, and refused by the form.
* Plugin forms have no responsive rules while there are no breakpoints at
  all: ``MILTON_BREAKPOINTS = {}`` from the start, and none added.

To give a plugin of your own responsive rules, see
:ref:`extending-responsive`.
