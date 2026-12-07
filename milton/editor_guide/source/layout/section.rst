Section
=======

A section is a band across the full width of the page. It is the outermost
building block of a layout: a page is usually a stack of sections, each with
rows, columns and content inside.

.. figure:: ../images/section/example.png
   :alt: Two sections below each other, the second one with a dark theme
   :width: 100%

   Two sections. The second has a theme. The content of both is kept to the
   same width in the middle of the page.


On the page
-----------

A section always fills the page from edge to edge. Its content is kept to
the width your site uses for content, so that text lines do not become too
long on wide screens. A background, such as the colour of a theme, covers
the full width.


The form
--------

.. figure:: ../images/section/form.png
   :alt: The form of the Section plugin
   :width: 100%

Label
   A name for the structure board, see :doc:`../basics`.

Type
   A variant of the section, for example a narrower one. Only shown if your
   site offers more than one.

Theme
   The look of the section and everything inside it. Use themes to set
   sections apart from each other. Only shown if your site offers themes
   for sections.

Padding
   The space above and below the section's content. Leave empty for space
   above and below. *Top only* and *Bottom only* remove it on the other
   side, and *No padding* removes both. Removing the padding between two
   sections of the same theme lets them read as one.

Hide
   A hidden section is not shown on the page at all, with everything inside
   it. In the structure board it stays, marked as hidden. Use this to
   prepare a section before it should appear, or to take one away for a
   while without deleting it.

Advanced settings
   Tag type and Attributes, see :doc:`../basics`.


What goes inside
----------------

Usually one or more :doc:`rows <row>`. Content plugins can also go straight
into a section when nothing has to stand side by side.


Tips
----

* Give every section a label. The structure board of a long page is then a
  table of contents.
* To hide a section only on small screens, use a responsive rule with the
  setting *Visibility* and not *Hide*, see :doc:`../responsive`.
