"""The test settings, with a database and media of their own and sample content plugins."""

import os
from pathlib import Path

from tests.settings import *  # noqa: F403
from tests.settings import INSTALLED_APPS, TEMPLATES

HERE = Path(__file__).resolve().parent

# run.py points this at a temporary directory.
WORK_DIR = Path(os.environ["MILTON_SCREENSHOTS_DIR"])

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": WORK_DIR / "screenshots.sqlite3",
    }
}
MEDIA_ROOT = WORK_DIR / "media"

INSTALLED_APPS = [*INSTALLED_APPS, "screenshots"]

TEMPLATES[0]["DIRS"] = [HERE / "templates", *TEMPLATES[0]["DIRS"]]
CMS_TEMPLATES = [("screenshots/page.html", "Screenshot")]

# Themes, so that the forms show the fields a site with themes has.
MILTON_SECTION_THEMES = [("light", "Light"), ("dark", "Dark")]
MILTON_CARD_THEMES = [("plain", "Plain"), ("outlined", "Outlined")]
MILTON_HERO_THEMES = [("dark", "Dark image, light text"), ("light", "Light image, dark text")]
MILTON_SLIDE_THEMES = [("dark", "Dark image, light text")]
MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES = [("badge", "Badge"), ("shade", "Shade")]

MILTON_SIZE_SETS = {
    "teaser": {"label": "Teaser", "width": 800, "aspect_ratio": 1.5},
    "square": {"label": "Square", "width": 600, "aspect_ratio": 1},
    "wide": {"label": "Wide", "width": 1600, "aspect_ratio": 2.4},
}
