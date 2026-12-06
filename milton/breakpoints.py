"""
Breakpoints: named screen widths, each standing for "screens up to this
width".

There are two kinds, and both are rows of ``milton.models.Breakpoint``:

- The **site's own**, from ``MILTON_BREAKPOINTS``. The settings are the truth
  for them: ``sync_breakpoints()`` writes them into the database and marks
  the rows, which editors can then neither change nor delete.
- Those **editors add** in the admin. The sync never touches them.

The sync finds a row by its name and updates it in place. It never deletes a
row and never creates a second one for a name, so whatever points at a
breakpoint keeps pointing at it: a slider's rules and the sizes of a size set
by foreign key, a plugin's responsive rules by name. A breakpoint that is
taken out of the settings stays as a row and is handed over to the editors.

The sync runs after ``migrate``, on the first request a process serves, and
whenever ``get_breakpoints()`` finds the rows differ from the settings.
"""

import logging

from django.db import transaction
from django.utils.translation import gettext

from .conf import BREAKPOINT_NAME, get_setting

logger = logging.getLogger(__name__)


def get_site_widths():
    """``MILTON_BREAKPOINTS`` as ``{name: width}``, without malformed entries."""
    configured = get_setting("MILTON_BREAKPOINTS") or {}
    if not isinstance(configured, dict):
        return {}
    return {
        name: width
        for name, width in configured.items()
        # What is left out here is reported by the system check milton.E008.
        if isinstance(name, str)
        and BREAKPOINT_NAME.match(name)
        and isinstance(width, int)
        and not isinstance(width, bool)
        and width > 0
    }


def get_site_breakpoints():
    """
    The site's own breakpoints, narrowest first, straight from the settings.

    They are ``Breakpoint`` objects that were not read from the database, so
    they have no primary key. Use them where a name and a width are all that
    is needed: this costs no query.
    """
    from .models import Breakpoint  # the models import this module

    return sorted(
        (
            Breakpoint(name=name, max_width=width, from_settings=True)
            for name, width in get_site_widths().items()
        ),
        key=lambda breakpoint: (breakpoint.max_width, breakpoint.name),
    )


def sync_breakpoints(rows=None):
    """
    Bring the rows of the site's own breakpoints in line with the settings.

    ``rows`` are the rows as they are, when the caller has read them already.
    Returns whether anything was written.
    """
    from .models import Breakpoint

    site = get_site_widths()
    if rows is None:
        rows = list(Breakpoint.objects.all())
    by_name = {row.name: row for row in rows}
    changed = False

    for name, width in site.items():
        row = by_name.get(name)
        if row is None:
            # Not create(): another process may be doing the same right now.
            Breakpoint.objects.update_or_create(
                name=name, defaults={"max_width": width, "from_settings": True}
            )
            changed = True
        elif row.max_width != width or not row.from_settings:
            # Also adopts a breakpoint an editor made before the site named one.
            Breakpoint.objects.filter(pk=row.pk).update(max_width=width, from_settings=True)
            changed = True

    # No longer in the settings: the row stays, and is the editors' from now on.
    released = [row.pk for row in rows if row.from_settings and row.name not in site]
    if released:
        Breakpoint.objects.filter(pk__in=released).update(from_settings=False)
        changed = True

    return changed


def get_breakpoints():
    """
    All breakpoints, narrowest first: the site's own and those editors added.

    Reads them from the database and syncs first where the rows differ from
    the settings.
    """
    from .models import Breakpoint

    rows = list(Breakpoint.objects.all())
    if sync_breakpoints(rows):
        rows = list(Breakpoint.objects.all())
    return rows


def get_bands(breakpoints=None):
    """
    The screens each breakpoint stands for by itself, as
    ``{name: (min_width, max_width)}``: those wider than the next narrower
    breakpoint, up to its own width. ``min_width`` is ``None`` for the
    narrowest breakpoint, whose screens start at nothing.

    With the default breakpoints, ``md`` is 481 to 768 pixels. "md and
    lower" is then every screen up to 768 pixels, "md and above" every
    screen from 481, and "md only" just those between.
    """
    if breakpoints is None:
        breakpoints = get_breakpoints()
    bands = {}
    narrower = None  # the widest width below the current one
    previous = None
    for breakpoint in sorted(breakpoints, key=lambda breakpoint: breakpoint.max_width):
        if previous is not None and previous < breakpoint.max_width:
            narrower = previous
        bands[breakpoint.name] = (narrower + 1 if narrower else None, breakpoint.max_width)
        previous = breakpoint.max_width
    return bands


def screens_precedence(min_width=None, max_width=None):
    """
    A sort key for things that are for some screens, the most specific
    first: a range of screens, the smallest first, then "up to" a width,
    narrowest first, then "from" a width, widest first. Where several apply
    to a screen, the one that sorts first counts.
    """
    if min_width and max_width:
        return (0, max_width - min_width, max_width)
    if max_width:
        return (1, max_width, 0)
    return (2, -(min_width or 0), 0)


def describe_band(name, band):
    """A breakpoint by its name and its own screens: "md (481 to 768 px)"."""
    min_width, max_width = band
    if min_width:
        return gettext("%(name)s (%(min)s to %(max)s px)") % {
            "name": name,
            "min": min_width,
            "max": max_width,
        }
    return gettext("%(name)s (up to %(max)s px)") % {"name": name, "max": max_width}


class BreakpointInlineMixin:
    """
    For an admin inline whose rows each belong to a breakpoint, in a foreign
    key called ``breakpoint``: a plain select of all breakpoints, without the
    admin's buttons for adding and changing one from there. Each breakpoint
    is listed by its name and its own screens, "md (481 to 768 px)", which is
    what "and lower", "and above" and "only" refer to.
    """

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == "breakpoint" and formfield is not None:
            for action in ("add", "change", "delete", "view"):
                setattr(formfield.widget, f"can_{action}_related", False)
            bands = get_bands()
            formfield.label_from_instance = lambda breakpoint: describe_band(
                breakpoint.name, bands[breakpoint.name]
            )
        return formfield


def sync_after_migrate(sender, using, **kwargs):
    """``post_migrate``: the table may be new, or not there at all."""
    from django.db import connections, router

    from .models import Breakpoint

    if using != router.db_for_write(Breakpoint):
        return
    # Migrating backwards can leave the app without the table.
    if Breakpoint._meta.db_table in connections[using].introspection.table_names():
        sync_breakpoints()


def sync_on_first_request(sender, **kwargs):
    """
    ``request_started``: sync once in every process, and so after every
    restart. Not in ``AppConfig.ready()``, where Django wants no queries.
    """
    from django.core.signals import request_started

    request_started.disconnect(dispatch_uid="milton.sync_breakpoints")
    try:
        with transaction.atomic():
            sync_breakpoints()
    except Exception:  # noqa: BLE001 - a request must not fail because of this
        # The migrations may not have run yet, and they sync as well; or this
        # is a test that may not use the database.
        logger.warning("Could not sync milton's breakpoints with the settings.", exc_info=True)
