Including the editor guide in a site's docs
===========================================

The :doc:`editor guide </editor/index>` describes milton's plugins for the
people who edit a site. It is written to become a chapter of the site's own
Sphinx documentation, next to the pages about the site's content types and
its other plugins.

The guide ships **inside the package**, in ``milton/editor_guide/source``,
so a site always gets the pages that match its installed milton.


Adding it to a Sphinx project
-----------------------------

1. In the site's ``conf.py``, copy the guide into a directory of its own
   inside the Sphinx source directory:

   .. code-block:: python

      from pathlib import Path

      from milton.editor_guide import copy_editor_guide

      copy_editor_guide(Path(__file__).parent / "content" / "plugins" / "milton")

2. Add its index to a toctree, for example on the site's page about
   plugins:

   .. code-block:: rst

      .. toctree::
         :maxdepth: 2

         milton/index

3. Keep the copy out of version control:

   .. code-block:: text

      # .gitignore
      docs/source/content/plugins/milton/

The copy is replaced on every docs build. Pages milton no longer has
disappear, and nothing in the directory should be edited.

``copy_editor_guide`` refuses to write into a directory that is not empty
and was not written by it, so a wrong path cannot delete a site's own
pages.

From a shell, without Sphinx's ``conf.py``, the same copy is:

.. code-block:: console

   python -m milton.editor_guide docs/source/content/plugins/milton


What makes it fit in
--------------------

* The guide only uses **relative** links and image paths, and no labels or
  references to anything outside its own directory. It works wherever it is
  mounted.
* It uses plain reStructuredText: no Sphinx extensions are needed.
* It never mentions milton, settings or code. Plugins are called by the
  names editors see in the plugin picker.
* Where a site decides something, the guide says so: "the themes your site
  offers", "some size sets come with your site".
* The screenshots show the plugin forms of a bare django CMS admin, in
  English.


Choosing what to include
------------------------

The guide's ``index`` page lists everything. A site that does not offer all
of milton's plugins to its editors can leave the index out and list the
pages it wants in a toctree of its own:

.. code-block:: rst

   .. toctree::
      :maxdepth: 1

      milton/basics
      milton/layout/section
      milton/layout/row
      milton/layout/column
      milton/content/responsive_image
      milton/responsive
      milton/cookbook/index

Sphinx warns about pages that are in no toctree. Exclude the ones that were
left out:

.. code-block:: python

   # conf.py
   exclude_patterns = [
       "content/plugins/milton/index.rst",
       "content/plugins/milton/content/slider.rst",
       "content/plugins/milton/content/hero.rst",
   ]

The pages of the guide:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Page
     - Content
   * - ``index``
     - Overview and table of contents
   * - ``basics``
     - How layout plugins nest, and the fields every plugin has
   * - ``layout/section``, ``row``, ``column``, ``flex``, ``divider``
     - One page per layout plugin
   * - ``content/responsive_image``, ``card``, ``hero``, ``collapsible``, ``slider``
     - One page per content plugin; overlays and slides are described with
       their parent
   * - ``responsive``
     - Responsive rules: what a plugin does differently on some screens
   * - ``cookbook/…``
     - Recipes for common layouts


Site-specific additions
-----------------------

What a site adds to milton is best documented in the site's own pages, next
to the guide: which themes exist and what they look like, which size sets
there are and when to use them, which text plugin goes inside a card.
Link to the guide's pages from there with ``:doc:``.


Translations
------------

The guide is written in English. A site with documentation in another
language translates it like its own pages, with Sphinx's gettext builder and
sphinx-intl: the copied pages get message catalogs under the site's
``locale`` directory. Translations survive the copy being replaced, because
the catalogs are outside the copied directory.

.. code-block:: console

   make gettext
   sphinx-intl update -p build/gettext -l de -d source/locale
