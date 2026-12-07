Layout cookbook
===============

Step-by-step recipes for common layouts. Each recipe shows the plugins and
how they are nested, the settings that matter, and the result.

.. toctree::
   :maxdepth: 1

   two_columns
   asymmetric
   card_grid
   responsive_columns
   image_and_text
   hero_page
   faq
   gallery


How to read the recipes
-----------------------

The nesting of the plugins is shown as a tree::

   Section
   └── Row (3 columns)
       ├── Column
       │   └── Text
       ├── Column
       │   └── Responsive image
       └── Column
           └── Text

This means: add a **Section**. Inside it, add a **Row** and set its number
of columns to 3. Inside the row, add three **Columns**, and inside each
column the content.

Settings are given in brackets. Everything that is not mentioned stays as
it is when you open the form.

"Text" stands for whatever your site offers for text. The recipes work the
same with headings, buttons or any other content.
