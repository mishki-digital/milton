"""
Responsive images from filer images.

A *size set* describes how an image is cropped and which ``srcset`` candidates
are generated for it. Size sets are configured by name in settings::

    MILTON_SIZE_SETS = {
        "teaser": {
            "label": _("Teaser"),
            "width": 800,
            "aspect_ratio": 1.5,
            # Optional. Without it, candidates are generated for every
            # width in MILTON_BREAKPOINTS below the base width.
            "sizes": [
                {"max_width": 480, "width": 440},
                {"max_width": 1024, "width": 640, "aspect_ratio": 1},
            ],
        },
    }

``width``, ``height`` and ``aspect_ratio`` (width / height) may be combined
freely; whatever is missing is derived from the image itself. A size is for
screens up to its ``max_width``, from its ``min_width``, or between the two.

Those are the site's own size sets. Editors can add more in the admin
(``milton.models.ImageSizeSet``); plugins and ``{% milton_image %}`` find
both by name.

What is rendered from that:

- An image is never enlarged: a size larger than the file is scaled down to
  what the file has, keeping the wanted proportions.
- ``srcset`` lists each display width once and twice as large, for screens
  with a high pixel density, as far as the file allows.
- ``sizes`` says the image is as wide as the screen up to its display width.
- Sizes that crop to other proportions than the size set itself cannot share
  one ``srcset``, because a browser picks from it by resolution and not by
  screen width. They become the ``<source media>`` elements of a ``<picture>``.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from django.utils.translation import gettext
from easy_thumbnails.files import get_thumbnailer

from .breakpoints import get_site_breakpoints, screens_precedence
from .conf import settings

logger = logging.getLogger(__name__)

# Formats easy-thumbnails can resize. Anything else (SVG, GIF, ...) is served
# unchanged.
RESIZABLE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

# A srcset candidate is left out when the next larger one is less than this
# many times as wide: two files that close are not worth a second thumbnail.
MIN_CANDIDATE_STEP = 1.2

# Two sizes count as the same crop while their proportions differ by less
# than this share; rounding to whole pixels alone moves them a little.
PROPORTION_TOLERANCE = 0.02


@dataclass(frozen=True)
class Size:
    """
    Another size, or crop, on some screens: those up to ``max_width`` pixels
    wide, those at least ``min_width`` wide, or those between the two.
    """

    max_width: int | None = None
    width: int | None = None
    height: int | None = None
    aspect_ratio: float | None = None
    min_width: int | None = None

    @property
    def media(self):
        """The screens the size is for, as a media condition."""
        return media_condition(self.min_width, self.max_width)

    @property
    def precedence(self):
        """
        Sorts sizes into the order in which a browser is to try them, the
        most specific first: a size for a range of screens, then sizes "up
        to" a width, narrowest first, then sizes "from" a width, widest
        first.
        """
        return screens_precedence(self.min_width, self.max_width)


@dataclass(frozen=True)
class SizeSet:
    name: str = ""
    label: str = ""
    width: int | None = None
    height: int | None = None
    aspect_ratio: float | None = None
    sizes: tuple[Size, ...] = ()


@dataclass(frozen=True)
class Candidate:
    url: str
    width: int


def media_condition(min_width=None, max_width=None):
    """``(min-width: 481px) and (max-width: 768px)``, or one of the two."""
    parts = []
    if min_width:
        parts.append(f"(min-width: {min_width}px)")
    if max_width:
        parts.append(f"(max-width: {max_width}px)")
    # Without either the size is for every screen.
    return " and ".join(parts) or "(min-width: 0px)"


def format_srcset(candidates):
    return ", ".join(f"{candidate.url} {candidate.width}w" for candidate in candidates)


@dataclass(frozen=True)
class Source:
    """A different crop on some screens: a ``<source>`` of a ``<picture>``."""

    media: str
    width: int
    height: int
    candidates: tuple[Candidate, ...]
    sizes: str

    @property
    def srcset(self):
        return format_srcset(self.candidates)


@dataclass(frozen=True)
class RenderedImage:
    src: str
    width: int | None = None
    height: int | None = None
    candidates: tuple[Candidate, ...] = field(default=())
    sizes: str = ""
    # Not empty when the image needs a <picture>; narrowest screen first.
    sources: tuple[Source, ...] = field(default=())

    @property
    def srcset(self):
        return format_srcset(self.candidates)


def get_site_size_sets():
    """The size sets in ``MILTON_SIZE_SETS``, keyed by name."""
    size_sets = {}
    for name, config in settings.MILTON_SIZE_SETS.items():
        size_sets[name] = SizeSet(
            name=name,
            label=str(config.get("label") or name.replace("_", " ").title()),
            width=config.get("width"),
            height=config.get("height"),
            aspect_ratio=config.get("aspect_ratio"),
            sizes=tuple(
                Size(
                    max_width=size.get("max_width"),
                    min_width=size.get("min_width"),
                    width=size.get("width"),
                    height=size.get("height"),
                    aspect_ratio=size.get("aspect_ratio"),
                )
                for size in config.get("sizes", ())
            ),
        )
    return size_sets


def get_size_sets():
    """
    All size sets, keyed by name: the site's own from ``MILTON_SIZE_SETS``,
    followed by those added in the admin.

    A name in the settings wins over the same name in the database.
    """
    from .models import ImageSizeSet  # the models import this module

    size_sets = get_site_size_sets()
    for row in ImageSizeSet.objects.prefetch_related("sizes__breakpoint"):
        size_sets.setdefault(row.name, row.as_size_set())
    return size_sets


def get_size_set(size_set):
    """Resolve a size set given as a ``SizeSet``, a name, or nothing."""
    if isinstance(size_set, SizeSet):
        return size_set
    if not size_set:
        return None
    name = str(size_set)
    resolved = get_site_size_sets().get(name)
    if resolved is None:
        from .models import ImageSizeSet

        # Only names the settings do not know cost a query.
        row = ImageSizeSet.objects.filter(name=name).prefetch_related("sizes__breakpoint").first()
        resolved = row.as_size_set() if row else None
    if resolved is None:
        logger.warning("Unknown milton size set %r; using the image's own size.", size_set)
    return resolved


def get_size_set_choices():
    return [(name, size_set.label) for name, size_set in get_size_sets().items()]


def describe_dimensions(width=None, height=None, aspect_ratio=None):
    """A size in words, such as "800 px wide, 3:2", for lists in the admin."""
    parts = []
    if width:
        parts.append(gettext("%(width)s px wide") % {"width": width})
    if height:
        parts.append(gettext("%(height)s px high") % {"height": height})
    if aspect_ratio:
        parts.append(format_aspect_ratio(aspect_ratio))
    return ", ".join(parts)


def format_aspect_ratio(aspect_ratio):
    """A ratio as editors write it: 1.5 becomes "3:2"."""
    for height in range(1, 11):
        width = round(aspect_ratio * height)
        if width and abs(width / height - aspect_ratio) < 0.005:
            return f"{width}:{height}"
    return f"{aspect_ratio:.2f}:1"


def target_dimensions(natural_width, natural_height, width=None, height=None, aspect_ratio=None):
    """
    The pixel size an image is rendered at, given any combination of a wanted
    width, height and aspect ratio. Missing values follow the natural size.
    """
    if aspect_ratio and width:
        return width, round(width / aspect_ratio)
    if aspect_ratio and height:
        return round(height * aspect_ratio), height
    if width and height:
        return width, height
    if aspect_ratio:
        return natural_width, round(natural_width / aspect_ratio)
    if width:
        return width, round(width * natural_height / natural_width)
    if height:
        return round(height * natural_width / natural_height), height
    return natural_width, natural_height


def fit_within(width, height, max_width, max_height):
    """Scale a size down, keeping its proportions, until it fits. Never up."""
    scale = min(1, max_width / width, max_height / height)
    return max(1, round(width * scale)), max(1, round(height * scale))


def same_proportions(first, second):
    """Whether two ``(width, height)`` sizes are the same crop."""
    return (
        abs(first[0] * second[1] - second[0] * first[1])
        <= PROPORTION_TOLERANCE * first[0] * second[1]
    )


def candidate_widths(display_widths, limit, keep=()):
    """
    The widths to offer in a ``srcset``: every display width once and twice
    as large, none wider than ``limit``, thinned out so neighbours differ by
    at least ``MIN_CANDIDATE_STEP``. Widths in ``keep`` are never thinned out.
    """
    wanted = {min(width * density, limit) for width in display_widths for density in (1, 2)}
    kept = []
    for width in sorted(wanted, reverse=True):
        if width in keep or not kept or kept[-1] >= width * MIN_CANDIDATE_STEP:
            kept.append(width)
    return sorted(kept)


def sizes_attribute(steps, base_width):
    """
    The ``sizes`` of an image that is ``width`` wide on the screens of each
    step and ``base_width`` wide on all others, but never wider than the
    screen.

    ``steps`` are ``(min_width, max_width, width)`` in the order a browser is
    to try them: the screens from ``min_width`` up to ``max_width``, where
    either may be ``None``.
    """
    entries = []
    covered = 0  # screens up to this width have an entry already
    for min_width, max_width, width in steps:
        media = media_condition(min_width, max_width)
        narrowest = max(covered, (min_width or 1) - 1)
        if narrowest < width and (max_width is None or width < max_width):
            # The step's screens that are narrower than the image.
            entries.append(f"{media_condition(min_width, width)} 100vw")
        if max_width is not None and width >= max_width:
            entries.append(f"{media} 100vw")
        else:
            entries.append(f"{media} {width}px")
        if not min_width and max_width:
            covered = max(covered, max_width)
    if covered < base_width:
        entries.append(f"(max-width: {base_width}px) 100vw")
    entries.append(f"{base_width}px")
    return ", ".join(entries)


def build_image(image, size_set=None):
    """
    Build the ``src``, ``srcset`` and ``sizes`` for a filer image, and the
    sources of a ``<picture>`` where its size set crops differently per
    screen width.

    Returns ``None`` without an image. Images that cannot be resized, or whose
    thumbnails fail to generate, are returned with their original URL only.
    """
    if not image:
        return None

    natural_width = int(image.width or 0)
    natural_height = int(image.height or 0)
    original = RenderedImage(
        src=image.url,
        width=natural_width or None,
        height=natural_height or None,
    )
    extension = (image.extension or "").lower()
    if extension not in RESIZABLE_EXTENSIONS or not natural_width or not natural_height:
        return original

    def dimensions(reference_width, reference_height, size):
        """A size's pixel dimensions, scaled down to what the file has."""
        return fit_within(
            *target_dimensions(
                reference_width, reference_height, size.width, size.height, size.aspect_ratio
            ),
            natural_width,
            natural_height,
        )

    size_set = get_size_set(size_set) or SizeSet()
    base = dimensions(natural_width, natural_height, size_set)

    # (the size's screens, (image width, image height)), in the order a
    # browser is to try them.
    steps = [
        (size, dimensions(*base, size))
        for size in sorted(size_set.sizes, key=lambda size: size.precedence)
    ]
    art_directed = any(not same_proportions(size, base) for _screens, size in steps)
    if not steps:
        # Without sizes of its own, the image gets a candidate for each of
        # the site's breakpoints.
        steps = [
            (Size(max_width=width), (width, round(width * base[1] / base[0])))
            for width in sorted({breakpoint.max_width for breakpoint in get_site_breakpoints()})
            if width < base[0]
        ]

    try:
        thumbnailer = get_thumbnailer(image)

        def thumbnail_url(width, height):
            return thumbnailer.get_thumbnail(
                {
                    "size": (width, height),
                    "crop": True,
                    "upscale": False,
                    "subject_location": image.subject_location,
                }
            ).url

        def candidates(crop, display_widths):
            """Thumbnails of one crop for showing it at ``display_widths``."""
            crop_width, crop_height = crop
            # The widest this crop can be cut from the file.
            limit = int(min(natural_width, natural_height * crop_width / crop_height))
            widths = candidate_widths(
                display_widths, limit, keep={crop_width, min(crop_width * 2, limit)}
            )
            return tuple(
                Candidate(
                    thumbnail_url(
                        width,
                        crop_height
                        if width == crop_width
                        else min(round(width * crop_height / crop_width), natural_height),
                    ),
                    width,
                )
                for width in widths
            )

        src = thumbnail_url(*base)
        if art_directed:
            sources = tuple(
                Source(
                    media=screens.media,
                    width=size[0],
                    height=size[1],
                    candidates=candidates(size, [size[0]]),
                    sizes=sizes_attribute([], size[0]),
                )
                for screens, size in steps
            )
            base_candidates = candidates(base, [base[0]])
            sizes = sizes_attribute([], base[0])
        else:
            sources = ()
            base_candidates = candidates(base, [size[0] for _screens, size in steps] + [base[0]])
            sizes = sizes_attribute(
                # Breakpoint candidates are as wide as their screen, which the
                # last entry of sizes says already.
                [(screens.min_width, screens.max_width, size[0]) for screens, size in steps]
                if size_set.sizes
                else [],
                base[0],
            )
    except Exception:  # noqa: BLE001 - a broken file must not break the page
        logger.exception("Could not generate thumbnails for image %s", getattr(image, "pk", "?"))
        return original

    # A srcset that only repeats src tells the browser nothing.
    if len(base_candidates) < 2:
        base_candidates = ()

    return RenderedImage(
        src=src,
        width=base[0],
        height=base[1],
        candidates=base_candidates,
        sizes=sizes if base_candidates else "",
        sources=sources,
    )


def get_image_caption(image, override=None):
    """The caption for an image: an explicit one, else the file's caption or author."""
    for value in (
        override,
        getattr(image, "default_caption", None),
        getattr(image, "author", None),
    ):
        if value and str(value).strip():
            return str(value).strip()
    return ""
