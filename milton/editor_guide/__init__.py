"""
The editor guide: documentation of milton's plugins for the people who edit a
site, written to become a chapter of the site's own Sphinx documentation.

The pages and their screenshots are in ``source/``, next to this file. Copy
them into a site's docs from its ``conf.py``, so that they always match the
installed milton::

    from pathlib import Path

    from milton.editor_guide import copy_editor_guide

    copy_editor_guide(Path(__file__).parent / "plugins" / "milton")

and add ``plugins/milton/index`` to a toctree. From a shell, the same is
``python -m milton.editor_guide docs/source/plugins/milton``.
"""

import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "source"

# Written into a copy, so that a later call knows the directory is its own.
MARKER = ".milton-editor-guide"

MARKER_TEXT = (
    "This directory is a copy of milton's editor guide, written by\n"
    "milton.editor_guide.copy_editor_guide(). It is replaced on every docs\n"
    "build: do not edit it, and keep it out of version control.\n"
)


def copy_editor_guide(target):
    """
    Copy the editor guide into the directory ``target`` and return its path.

    A copy from an earlier call is replaced, so pages that milton no longer
    has disappear. Any other directory that is not empty is left alone and a
    ``FileExistsError`` is raised, so a wrong path cannot delete a site's own
    pages.
    """
    target = Path(target)
    if target.exists():
        if not target.is_dir():
            raise FileExistsError(f"{target} exists and is not a directory.")
        if any(target.iterdir()) and not (target / MARKER).exists():
            raise FileExistsError(
                f"{target} is not empty and was not written by copy_editor_guide(). "
                "Choose a directory of its own for the editor guide."
            )
        shutil.rmtree(target)
    shutil.copytree(SOURCE, target)
    (target / MARKER).write_text(MARKER_TEXT, encoding="utf-8")
    return target
