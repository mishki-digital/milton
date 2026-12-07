"""
Milton's settings, with their defaults.

Read them through ``milton.conf.settings`` so a missing project setting falls
back to the default here::

    from milton.conf import settings

    settings.MILTON_GRID_COLUMNS

Values are looked up on every access, so ``override_settings`` works in tests.
"""

import re

from django.conf import settings as django_settings
from django.utils.translation import gettext_lazy as _

DEFAULTS = {
    # Number of tracks in the layout grid. The shipped CSS supports up to 12.
    "MILTON_GRID_COLUMNS": 12,
    # HTML tags an editor may pick for layout plugins. The first is the default.
    "MILTON_TAG_CHOICES": ("div", "section", "article", "header", "footer", "aside"),
    # Template variants: (value, label, template). With fewer than two entries
    # the field is hidden in the plugin form.
    "MILTON_SECTION_TYPES": (("default", _("Default"), "milton/plugins/section.html"),),
    "MILTON_RESPONSIVE_IMAGE_TYPES": (
        ("default", _("Default"), "milton/plugins/responsive_image.html"),
    ),
    "MILTON_HERO_TYPES": (("default", _("Default"), "milton/plugins/hero.html"),),
    "MILTON_CARD_TYPES": (("default", _("Default"), "milton/plugins/card.html"),),
    # Theme hooks: (value, label). Milton only emits a class such as
    # ``section-theme-<value>``; the project styles it. While a list is
    # empty, the plugin form has no theme field.
    "MILTON_SECTION_THEMES": (),
    "MILTON_ROW_THEMES": (),
    "MILTON_COLUMN_THEMES": (),
    "MILTON_HERO_THEMES": (),
    "MILTON_CARD_THEMES": (),
    "MILTON_SLIDE_THEMES": (),
    "MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES": (),
    # What a slider does where an editor leaves a field empty. A project may
    # override any subset of these keys.
    "MILTON_SLIDER_DEFAULTS": {
        "slides_per_view": "1",
        "space_between": 0,
        "speed": 300,
        "effect": "slide",
        "centered_slides": False,
        "autoplay": False,
        "navigation": True,
    },
    # The site's own breakpoints: named screen widths (px). Each name stands
    # for "screens up to this width". They are kept as rows of
    # milton.models.Breakpoint, where editors can add more; see
    # milton.breakpoints. Editors' responsive rules are for the screens of a
    # breakpoint; ``manage.py milton_scss`` writes these for the project's SCSS.
    # The widths here also give the srcset candidates of images without their
    # own sizes.
    "MILTON_BREAKPOINTS": {"sm": 480, "md": 768, "lg": 1024, "xl": 1440},
    # Named image size sets, see milton.images.
    "MILTON_SIZE_SETS": {},
    # The placeholder slots of a PageContentModel, see milton.pages.
    "MILTON_PAGE_CONTENT_SLOTS": ("header_content", "additional_content"),
}


def get_setting(name, default=None):
    """Return a project setting, falling back to milton's default for it."""
    return getattr(django_settings, name, DEFAULTS.get(name, default))


# Breakpoint names become part of class names and form field names.
BREAKPOINT_NAME = re.compile(r"^[a-z][a-z0-9]*$")


def get_slider_defaults():
    """Milton's slider defaults with the project's MILTON_SLIDER_DEFAULTS on top."""
    return {
        **DEFAULTS["MILTON_SLIDER_DEFAULTS"],
        **getattr(django_settings, "MILTON_SLIDER_DEFAULTS", {}),
    }


class Settings:
    def __getattr__(self, name):
        if name not in DEFAULTS:
            raise AttributeError(f"Unknown milton setting: {name}")
        return get_setting(name)


settings = Settings()
