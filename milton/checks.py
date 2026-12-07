from django.core import checks

from .conf import BREAKPOINT_NAME, DEFAULTS, settings

# The shipped CSS generates column classes up to this number.
MAX_CSS_GRID_COLUMNS = 12


def is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


@checks.register(checks.Tags.compatibility)
def check_settings(app_configs, **kwargs):
    errors = []

    columns = settings.MILTON_GRID_COLUMNS
    if not is_positive_int(columns):
        errors.append(
            checks.Error(
                "MILTON_GRID_COLUMNS must be a positive integer.",
                id="milton.E001",
            )
        )
    elif columns > MAX_CSS_GRID_COLUMNS:
        errors.append(
            checks.Warning(
                f"MILTON_GRID_COLUMNS is {columns}, but milton's CSS only ships "
                f"column classes up to {MAX_CSS_GRID_COLUMNS}.",
                hint="Compile milton's SCSS with a larger $grid-columns, or lower the setting.",
                id="milton.W001",
            )
        )

    if not settings.MILTON_TAG_CHOICES:
        errors.append(
            checks.Error(
                "MILTON_TAG_CHOICES must list at least one HTML tag.",
                id="milton.E002",
            )
        )

    for name in (
        "MILTON_SECTION_TYPES",
        "MILTON_RESPONSIVE_IMAGE_TYPES",
        "MILTON_HERO_TYPES",
        "MILTON_CARD_TYPES",
    ):
        for entry in getattr(settings, name):
            if isinstance(entry, str) or len(entry) != 3:
                errors.append(
                    checks.Error(
                        f"Each entry of {name} must be a (value, label, template) tuple.",
                        obj=repr(entry),
                        id="milton.E003",
                    )
                )

    for name in (
        "MILTON_SECTION_THEMES",
        "MILTON_ROW_THEMES",
        "MILTON_COLUMN_THEMES",
        "MILTON_HERO_THEMES",
        "MILTON_CARD_THEMES",
        "MILTON_SLIDE_THEMES",
        "MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES",
    ):
        for entry in getattr(settings, name):
            if not isinstance(entry, str) and len(entry) != 2:
                errors.append(
                    checks.Error(
                        f"Each entry of {name} must be a (value, label) tuple or a string.",
                        obj=repr(entry),
                        id="milton.E006",
                    )
                )

    slider_defaults = settings.MILTON_SLIDER_DEFAULTS
    known = DEFAULTS["MILTON_SLIDER_DEFAULTS"]
    if not isinstance(slider_defaults, dict):
        errors.append(checks.Error("MILTON_SLIDER_DEFAULTS must be a dict.", id="milton.E007"))
    else:
        for key in sorted(set(slider_defaults) - set(known)):
            errors.append(
                checks.Error(
                    f"MILTON_SLIDER_DEFAULTS has an unknown key {key!r}.",
                    hint="Known keys: " + ", ".join(sorted(known)) + ".",
                    id="milton.E007",
                )
            )

    breakpoints = settings.MILTON_BREAKPOINTS
    if not isinstance(breakpoints, dict):
        errors.append(
            checks.Error(
                "MILTON_BREAKPOINTS must be a dict of names and widths in pixels.",
                hint='For example {"sm": 480, "md": 768, "lg": 1024, "xl": 1440}.',
                id="milton.E008",
            )
        )
    else:
        for name, width in breakpoints.items():
            if not isinstance(name, str) or not BREAKPOINT_NAME.match(name):
                errors.append(
                    checks.Error(
                        f"MILTON_BREAKPOINTS has the name {name!r}; names must be "
                        "lowercase letters and digits, starting with a letter.",
                        id="milton.E008",
                    )
                )
            if not is_positive_int(width):
                errors.append(
                    checks.Error(
                        f"MILTON_BREAKPOINTS[{name!r}] must be a width in pixels, "
                        "as a positive integer.",
                        id="milton.E008",
                    )
                )

    size_sets = settings.MILTON_SIZE_SETS
    if not isinstance(size_sets, dict):
        errors.append(checks.Error("MILTON_SIZE_SETS must be a dict.", id="milton.E004"))
    else:
        for key, config in size_sets.items():
            if not isinstance(config, dict):
                errors.append(
                    checks.Error(
                        f"MILTON_SIZE_SETS[{key!r}] must be a dict.",
                        id="milton.E004",
                    )
                )
                continue
            for size in config.get("sizes", ()):
                if not (size.get("max_width") or size.get("min_width")):
                    errors.append(
                        checks.Error(
                            f"Every size in MILTON_SIZE_SETS[{key!r}] needs a 'max_width', "
                            "a 'min_width' or both.",
                            id="milton.E005",
                        )
                    )

    slots = settings.MILTON_PAGE_CONTENT_SLOTS
    if isinstance(slots, str) or not all(isinstance(slot, str) and slot for slot in slots):
        errors.append(
            checks.Error(
                "MILTON_PAGE_CONTENT_SLOTS must be a list of placeholder slot names.",
                hint='For example ("header_content", "additional_content").',
                id="milton.E009",
            )
        )

    return errors
