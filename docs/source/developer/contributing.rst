Working on milton
=================

Setting up
----------

.. code-block:: console

   uv venv
   uv pip install -e . --group dev
   pytest
   ruff check . && ruff format --check .

Tests run against the settings in ``tests/settings.py`` and need no
database setup. CI runs them on django CMS 5.0 and 5.1.


The demo project
----------------

The test settings double as a small demo project, with page templates in
``tests/templates``. Like any project, it needs no CSS of its own for the
responsive rules:

.. code-block:: console

   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver

Its database is ``tests/demo.sqlite3``, which is not under version control.


Rules of the house
------------------

* **No visual design.** See :doc:`frontend` for what the CSS may contain.
* **Options come from settings**, are optional and never need a migration.
  A form field with nothing to choose is hidden.
* **A theme field per plugin** follows one rule: its choices come from the
  plugin's own ``MILTON_<PLUGIN>_THEMES`` setting, and without the setting
  the field does not appear.
* **Content comes from child plugins.** Milton has no text fields for
  content and does not depend on a text plugin.
* **Layout fields get responsive rules.** A new field that affects layout
  belongs in the plugin's ``responsive_fields``, and what its values do in
  the plugin's ``get_rule_styles``: the same declarations as its modifier
  classes in ``frontend/src/styles``. A test in
  ``tests/test_breakpoints.py`` compares the two with the built
  ``milton.css``; a new plugin joins its list of plugins.
* **Editors read the form.** Labels and help texts are written for people
  who do not know CSS. A change to a form is a change to the editor guide.


Building the documentation
--------------------------

.. code-block:: console

   uv pip install --group docs
   cd docs
   make html          # on Windows: make.bat html

The result is in ``docs/build/html``. Build with ``-W`` to turn warnings
into errors:

.. code-block:: console

   sphinx-build -W -b html source build/html

The documentation has two parts with two homes:

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - Part
     - Sources
     - Why there
   * - Developer documentation
     - ``docs/source/developer``
     - Only read here.
   * - Editor guide
     - ``milton/editor_guide/source``
     - Ships in the package, so that sites can include it in their own
       docs, see :doc:`editor_guide`.

``docs/source/editor`` is a copy of the editor guide that ``conf.py``
makes on every build. It is not under version control: **edit the pages in
the package**.

Writing for the editor guide
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The guide is included in other sites' documentation, so its pages

* use relative links and image paths only, and no references to pages
  outside the guide,
* use plain reStructuredText without Sphinx extensions,
* do not mention milton, settings, classes or code,
* call fields by the labels in the forms, and
* say "if your site offers …" where a setting decides.


Regenerating the screenshots
----------------------------

Every picture in the editor guide is generated, not captured by hand:

.. code-block:: console

   python docs/screenshots/run.py              # all of them
   python docs/screenshots/run.py row slider   # only these scenes

The script builds pages of plugins in a temporary database, starts the demo
server and photographs the plugin forms and the rendered pages with a real
browser. When a form or a template changes, running it again brings the
guide up to date. Commit the changed pictures with the change that caused
them.

It needs the ``docs`` dependency group and a Chromium-based browser.
Microsoft Edge or Google Chrome are used if installed; otherwise run
``playwright install chromium`` once.

``docs/screenshots`` is a small Django app on top of the test settings:

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - File
     - Content
   * - ``run.py``
     - The scenes and the code that takes the pictures
   * - ``settings.py``
     - The test settings, plus themes and size sets so that the forms show
       the fields a configured site has
   * - ``cms_plugins.py``, ``models.py``
     - Plugins for sample headings, texts and buttons: stand-ins for a
       site's text plugin
   * - ``static/screenshots/preview.css``
     - The look of the examples. Milton has none of its own, so this file
       plays the project.

Adding a picture
~~~~~~~~~~~~~~~~

A scene is a function that builds plugins and returns the pictures to take:

.. code-block:: python

   def scene_divider(b):
       page, ph = b.page("Divider")
       section = b.section(ph)
       b.text(ph, section, 0)
       divider = b.add(ph, "DividerPlugin", section)
       b.text(ph, section, 1)
       return [
           Example("divider/example", b.url(page), width=800),
           Form("divider/form", divider.pk, open=("Responsive rules",)),
       ]

``Example``
   The page as visitors see it, at a viewport width. ``outlines=True``
   draws outlines around sections, rows and columns.

``Form``
   A plugin's form. ``open`` names folded sections to open first. ``only``
   is a CSS selector for a picture of one part of the form.

``Structure``
   A page's structure board.

``Admin``
   A page of the Django admin, without its navigation.

The name of a picture is its path below
``milton/editor_guide/source/images``, without ``.png``. Add the function
to ``SCENES`` and reference the picture from a page of the guide with a
relative path. A scene that adds something every other form would show as
well, such as a breakpoint, is also named in ``ALONE`` and then gets a run
of its own:

.. code-block:: rst

   .. figure:: ../images/divider/example.png
      :alt: A line between two blocks of text
      :width: 100%

Pictures are reduced to 256 colours when they are saved. All of them
together are about 0.6 megabytes, which matters because they are part of
the installed package.


Translations
------------

The docs are prepared for translation with Sphinx's gettext builder, in the
way the editor guide is translated in a site:

.. code-block:: console

   make gettext
   make update-de     # writes source/locale/de
   make html-de

No translation exists yet.


Releasing
---------

1. Set the version in ``milton/__init__.py`` and move the "Unreleased"
   entries of ``CHANGELOG.md`` under it. Set the same version in the badge
   and the install instructions of ``README.md`` and in :doc:`installation`;
   a test fails while they name another one.
2. Run ``npm run build`` in ``frontend/`` and commit the built files if
   they changed.
3. Regenerate the screenshots if a form or template changed.
4. Run the tests and build the docs.
5. Commit, and tag the commit with the version and a leading ``v``, such as
   ``v0.1.0``. Sites install milton from that tag, see :doc:`installation`.
