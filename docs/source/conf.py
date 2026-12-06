"""Sphinx configuration for milton's documentation."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# Milton and its test settings, which the API reference is imported with.
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")

import django  # noqa: E402

django.setup()

import milton  # noqa: E402
from milton.editor_guide import copy_editor_guide  # noqa: E402

# The editor guide ships inside the package, so that a site's own docs can
# include it. Milton's docs include it the same way a site does.
copy_editor_guide(HERE / "editor")

# -- Project information -----------------------------------------------------

project = "milton"
author = "Alex"
copyright = f"2026, {author}"
release = milton.__version__
version = release

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
    "myst_parser",
]

exclude_patterns = []
templates_path = ["_templates"]

autodoc_member_order = "bysource"
autodoc_typehints = "none"

# The changelog is Markdown; everything else is reStructuredText.
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

# -- Internationalization ----------------------------------------------------

language = "en"
locale_dirs = ["locale/"]
gettext_compact = False

# -- Options for HTML output -------------------------------------------------

html_theme = "pydata_sphinx_theme"
html_title = f"milton {release}"
html_theme_options = {
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "secondary_sidebar_items": ["page-toc"],
}
