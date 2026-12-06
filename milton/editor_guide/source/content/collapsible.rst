Collapsible
===========

A collapsible is content that opens and closes when a visitor clicks its
title. Several of them below each other make an accordion, as used for
questions and answers.

.. figure:: ../images/collapsible/example.png
   :alt: Three collapsibles below each other, the second one open
   :width: 100%

   Three collapsibles of one group. The second is open.


The form
--------

.. figure:: ../images/collapsible/form.png
   :alt: The form of the Collapsible plugin
   :width: 100%

Label
   A name for the structure board. Without one, the trigger text is shown.

Trigger text
   The title visitors click to open and close the collapsible.

Initially open
   Shows the content when the page opens. Visitors can still close it.

Advanced settings
   Group
      A short name without spaces, such as ``faq``. Collapsibles with the
      same group belong together: **opening one closes the others**. Leave
      empty for a collapsible that opens and closes on its own.

   Anchor
      A short name without spaces, such as ``opening-hours``. It makes the
      collapsible linkable: a link to the page that ends in
      ``#opening-hours`` opens the page with this collapsible open. Each
      anchor may only be used once on a page.

   Attributes
      See :doc:`../basics`.


What goes inside
----------------

The content that is shown when the collapsible is open: text, pictures,
anything.


A trigger that is more than text
--------------------------------

For a title with an icon, a picture or several lines, add a **Collapsible
trigger** inside the collapsible and put the plugins for the title inside
it. Everything inside the trigger becomes the clickable title; everything
else in the collapsible is the content. The *Trigger text* field is then
not used.

::

   Collapsible
   ├── Collapsible trigger
   │   └── (plugins that form the title)
   └── (plugins that form the content)


Tips
----

* For a list of questions and answers, see :doc:`../cookbook/faq`.
* Do not hide important content in collapsibles. Visitors only see the
  titles at first.
