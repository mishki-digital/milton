The basics
==========

Plugins are the building blocks of a page. You add them in **Structure
mode**, where every plugin of the page is listed as a tree. This page
explains what the layout and content plugins have in common.


Plugins inside plugins
----------------------

Most of these plugins are containers: other plugins go inside them. A
layout is built by nesting them in this order::

   Section
   └── Row
       └── Column
           └── your content: text, images, cards, …

* A :doc:`Section <layout/section>` is the outermost block. It spans the
  full width of the page.
* A :doc:`Row <layout/row>` sits inside a section and places its columns
  side by side.
* A :doc:`Column <layout/column>` sits inside a row and holds the content.

.. figure:: images/basics/structure.png
   :alt: The structure board with a section that contains a row with three columns
   :width: 100%

   A section with a row of three columns in the structure board. Plugins
   that are indented sit inside the plugin above them.

To put a plugin inside another one, click the **+** of the outer plugin in
the structure board and choose the new plugin from the list. You can also
drag a plugin onto another one.

Some plugins can only be added in one place, and are only offered there:

* a **Column** inside a Row,
* a **Responsive image overlay** inside a Responsive image,
* a **Slide** inside a Slider,
* a **Collapsible trigger** inside a Collapsible.

For a simple page you do not need all three levels. Content can go straight
into a section. Rows and columns are for content that should stand side by
side.


Content comes from the plugins inside
-------------------------------------

Cards, heroes, slides and responsive image overlays have no text field of their own.
Their text is whatever you put inside them: add a text plugin, a heading or
a button as a child, as you would in a column.


Fields every plugin has
-----------------------

Label
   A name for your own orientation. It is shown next to the plugin in the
   structure board and nowhere on the page. Labels such as "Team" or
   "Opening hours" make a long page much easier to find your way around.

Advanced settings
   A section that is folded away at the bottom of the form. Click its title
   to open it. Most of the time you can leave it alone.

   Attributes
      Extra technical attributes for the element, such as a class. Only use
      this when your site's developers ask you to.

   Tag type
      Layout plugins only. The HTML element used for the block. Leave it as
      it is unless you have a reason to change it.

Rules for smaller screens
   At the bottom of every form are sections such as *Screens up to 768 px*.
   There you can say what should be different on smaller screens, or hide
   the plugin on them. See :doc:`responsive`.


Fields some plugins have
------------------------

Theme
   A look for the plugin and what is inside it, for example a dark
   background with light text. Which themes exist depends on your site, and
   a plugin only has this field if your site offers themes for it.

Type
   A variant of the plugin with another arrangement. The field only appears
   if your site offers more than one variant.

Size set
   For plugins with an image: the shape the image is cut to and the sizes it
   is delivered in. See :doc:`content/responsive_image` and :doc:`sizes`.

Link
   For images, cards, heroes and slides. It is folded away under *Link*.
   Choose what to link to, such as a page of the site or an address on the
   web. *Link target* decides whether the link opens in a new window.


Empty fields mean "the usual"
-----------------------------

Many fields can be left empty, and then do what is usual on your site: a
row without a gap setting has the standard gap, an image without
alternative text uses the text stored with the image file. You only fill in
what should differ.
