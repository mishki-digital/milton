from dataclasses import dataclass, replace

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..breakpoints import get_bands, screens_precedence
from ..conf import get_slider_defaults
from ..fields import SettingChoicesField, SizeSetField
from ..helpers import parse_aspect_ratio
from ..images import SizeSet, get_size_set
from .base import MiltonPlugin
from .breakpoints import AppliesTo, Breakpoint, ScreensMixin
from .mixins import CaptionMixin, ImageMixin, LinkMixin

SLIDES_PER_VIEW_CHOICES = [
    ("auto", _("Auto: each slide keeps its own width")),
    ("1", "1"),
    ("2", "2"),
    ("3", "3"),
    ("4", "4"),
    ("5", "5"),
    ("6", "6"),
]


def slides_per_view_option(value):
    return "auto" if value == "auto" else int(value)


@dataclass(frozen=True)
class RuleSetting:
    """
    A setting of the slider that a responsive rule can change.

    ``name`` is the key in a rule's settings and, where the slider has such a
    field, the name of that field. ``option`` is Swiper's name for it.
    """

    name: str
    label: str
    option: str
    #: "choice", "number" or "boolean"
    kind: str
    choices: tuple = ()
    unit: str = ""
    minimum: int = 0
    #: What Swiper does by itself: the option is only written out when a
    #: slider or one of its rules says something else. ``None``: always.
    default: object = None
    #: Has no meaning with the fade effect, which shows one slide at a time.
    layout: bool = False

    def clean(self, value):
        """The value as it is stored, or a ``ValidationError``."""
        if self.kind == "boolean":
            if isinstance(value, bool):
                return value
        elif self.kind == "choice":
            if isinstance(value, str) and value in dict(self.choices):
                return value
        else:
            if isinstance(value, str) and value.strip().isdigit():
                value = int(value)
            if isinstance(value, int) and not isinstance(value, bool):
                if value >= self.minimum:
                    return value
                raise ValidationError(
                    _("%(setting)s: enter %(minimum)s or more.")
                    % {"setting": self.label, "minimum": self.minimum}
                )
        raise ValidationError(_("%(setting)s: enter a value.") % {"setting": self.label})

    def to_option(self, value):
        """The value as Swiper wants it."""
        return slides_per_view_option(value) if self.name == "slides_per_view" else value


#: What Swiper can change at a breakpoint, of the things milton's slider
#: uses. In the order in which the form offers them.
#:
#: Not here, although Swiper takes them in a breakpoint: ``enabled``, which
#: leaves a slider in the wrong place when the window is resized across the
#: breakpoint; ``direction`` and ``grid``, which milton's slider does not
#: have. The effect, autoplay and the keyboard cannot change at a breakpoint.
RULE_SETTINGS = {
    setting.name: setting
    for setting in (
        RuleSetting(
            "slides_per_view",
            _("Slides per view"),
            "slidesPerView",
            "choice",
            # The short form of "auto": the line of a rule has little room.
            choices=(("auto", _("Auto")), *SLIDES_PER_VIEW_CHOICES[1:]),
            layout=True,
        ),
        RuleSetting(
            "slides_per_group",
            _("Slides per group"),
            "slidesPerGroup",
            "number",
            minimum=1,
            default=1,
            layout=True,
        ),
        RuleSetting(
            "space_between", _("Space between"), "spaceBetween", "number", unit="px", layout=True
        ),
        RuleSetting(
            "centered_slides", _("Centered slides"), "centeredSlides", "boolean", layout=True
        ),
        RuleSetting(
            "slides_offset_before",
            _("Offset before"),
            "slidesOffsetBefore",
            "number",
            unit="px",
            layout=True,
        ),
        RuleSetting(
            "slides_offset_after",
            _("Offset after"),
            "slidesOffsetAfter",
            "number",
            unit="px",
            layout=True,
        ),
        RuleSetting("speed", _("Speed"), "speed", "number", unit="ms", minimum=1),
        RuleSetting("loop", _("Loop"), "loop", "boolean"),
        # Sent as booleans; the slider script turns them into Swiper's
        # ``{enabled: …}``.
        RuleSetting("navigation", _("Navigation"), "navigation", "boolean"),
        RuleSetting("pagination", _("Pagination"), "pagination", "boolean"),
        RuleSetting("allow_touch_move", _("Swiping"), "allowTouchMove", "boolean", default=True),
    )
}


def clean_rule_settings(value):
    """
    A rule's settings as they are stored, ``{name: value}`` in the order of
    ``RULE_SETTINGS``, or a ``ValidationError``.
    """
    if not isinstance(value, dict):
        raise ValidationError(_("Add at least one setting."))
    unknown = [name for name in value if name not in RULE_SETTINGS]
    if unknown:
        raise ValidationError(
            _("Unknown setting: %(names)s.") % {"names": ", ".join(map(str, unknown))}
        )
    errors, cleaned = [], {}
    for name, setting in RULE_SETTINGS.items():
        if name in value:
            try:
                cleaned[name] = setting.clean(value[name])
            except ValidationError as error:
                errors.append(error)
    if errors:
        raise ValidationError(errors)
    if not cleaned:
        raise ValidationError(_("Add at least one setting."))
    return cleaned


def resolve_rules(base, rules):
    """
    What applies on which screens, from a slider's own values and its rules.

    ``base`` is ``{name: value}`` and ``rules`` are ``(min_width, max_width,
    {name: value})`` with ``None`` for an open end. Returns ``[(start,
    {name: value})]``, narrowest screens first: from ``start`` pixels on, up
    to the next entry, these values apply. The values are those of every
    setting that any rule changes; the first entry starts at 0.

    Where several rules change the same setting on a screen, the most
    specific rule counts, as ``milton.breakpoints.screens_precedence()``
    sorts them.
    """
    changed = [name for name in base if any(name in values for *_screens, values in rules)]
    starts = {0}
    for min_width, max_width, _values in rules:
        if min_width:
            starts.add(min_width)
        if max_width:
            starts.add(max_width + 1)
    # The least specific first, so that the most specific has the last word.
    ordered = sorted(rules, key=lambda rule: screens_precedence(rule[0], rule[1]), reverse=True)

    steps = []
    for start in sorted(starts):
        values = {name: base[name] for name in changed}
        for min_width, max_width, rule_values in ordered:
            if (min_width or 0) <= start and (max_width is None or start <= max_width):
                values.update((name, rule_values[name]) for name in changed if name in rule_values)
        if not steps or steps[-1][1] != values:
            steps.append((start, values))
    return steps


class Slider(MiltonPlugin):
    """
    A slider of Slide plugins.

    Fields left empty follow ``MILTON_SLIDER_DEFAULTS``, so a project sets its
    usual slider behaviour once and editors only record exceptions.
    """

    class Effect(models.TextChoices):
        SLIDE = "slide", _("Slide")
        FADE = "fade", _("Fade")

    class Pagination(models.TextChoices):
        BULLETS = "bullets", _("One button per slide")
        FRACTION = "fraction", _("Current slide and total, such as 2 / 5")

    slides_per_view = models.CharField(
        _("Slides per view"),
        max_length=8,
        choices=SLIDES_PER_VIEW_CHOICES,
        blank=True,
        default="",
        help_text=_("Number of slides visible at a time."),
    )
    slides_per_group = models.PositiveIntegerField(
        _("Slides per group"),
        default=1,
        validators=[MinValueValidator(1)],
        help_text=_("Number of slides that move at a time."),
    )
    space_between = models.PositiveIntegerField(
        _("Space between"),
        null=True,
        blank=True,
        help_text=_("Distance between slides in pixels."),
    )
    speed = models.PositiveIntegerField(
        _("Speed"),
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text=_("Duration of the transition between slides in milliseconds."),
    )
    effect = models.CharField(
        _("Effect"),
        max_length=8,
        choices=Effect.choices,
        blank=True,
        default="",
        help_text=_("Fading always shows one slide at a time."),
    )
    centered_slides = models.BooleanField(
        _("Centered slides"),
        null=True,
        blank=True,
        help_text=_("Center the active slide instead of aligning it to the start."),
    )
    autoplay = models.BooleanField(
        _("Autoplay"),
        null=True,
        blank=True,
        help_text=_(
            "Advance automatically. Pauses while the pointer is over the slider and "
            "is switched off for visitors who prefer reduced motion."
        ),
    )
    autoplay_delay = models.PositiveIntegerField(
        _("Autoplay delay"),
        default=5000,
        help_text=_("Time each slide stays when autoplay is on, in milliseconds."),
    )
    navigation = models.BooleanField(
        _("Navigation"),
        null=True,
        blank=True,
        help_text=_("Show previous and next buttons."),
    )
    pagination = models.CharField(
        _("Pagination"),
        max_length=16,
        choices=Pagination.choices,
        blank=True,
        default="",
        help_text=_("Leave empty for no pagination."),
    )
    loop = models.BooleanField(
        _("Loop"),
        default=True,
        help_text=_("Continue with the first slide after the last."),
    )
    keyboard = models.BooleanField(
        _("Keyboard"),
        default=True,
        help_text=_("Let the arrow keys change slides."),
    )
    initial_slide = models.PositiveIntegerField(
        _("First slide"),
        default=1,
        validators=[MinValueValidator(1)],
        help_text=_("Number of the slide shown first."),
    )
    slides_offset_before = models.PositiveIntegerField(
        _("Offset before"),
        default=0,
        help_text=_("Empty space before the first slide in pixels."),
    )
    slides_offset_after = models.PositiveIntegerField(
        _("Offset after"),
        default=0,
        help_text=_("Empty space after the last slide in pixels."),
    )
    aspect_ratio = models.CharField(
        _("Aspect ratio"),
        max_length=16,
        blank=True,
        default="",
        help_text=_(
            "Fits every slide into one shape, written as 16:9. "
            "Leave empty to let slides keep their own height."
        ),
    )
    size_set = SizeSetField(
        verbose_name=_("Size set for slide images"),
        help_text=_("Crop and sizes for the images of all slides."),
    )

    class Meta:
        verbose_name = _("Slider")
        verbose_name_plural = _("Sliders")

    def clean(self):
        super().clean()
        if self.aspect_ratio and parse_aspect_ratio(self.aspect_ratio) is None:
            raise ValidationError(
                {"aspect_ratio": _("Write the aspect ratio as width:height, such as 16:9.")}
            )

    def copy_relations(self, oldinstance):
        # django CMS copies the plugin itself; rows that point at it are ours.
        self.responsive_rules.all().delete()
        for rule in oldinstance.responsive_rules.all():
            rule.pk = None
            rule.slider = self
            rule.save()

    def get_short_description(self):
        if self.label:
            return self.label
        return gettext("%(count)s per view") % {"count": self.get_effective("slides_per_view")}

    def get_effective(self, name):
        """A field's value, or the project default when the field is empty."""
        value = getattr(self, name)
        if value is None or value == "":
            return get_slider_defaults()[name]
        return value

    def get_aspect_ratio(self):
        return parse_aspect_ratio(self.aspect_ratio)

    def get_slide_size_set(self):
        """The size set slide images are rendered with, or ``None``."""
        size_set = get_size_set(self.size_set)
        ratio = self.get_aspect_ratio()
        if ratio is None:
            return size_set
        # The slider's shape wins over whatever crop the size set describes.
        size_set = size_set or SizeSet()
        return replace(
            size_set,
            aspect_ratio=ratio[0] / ratio[1],
            height=None,
            sizes=tuple(replace(size, aspect_ratio=None, height=None) for size in size_set.sizes),
        )

    def get_rule_base(self):
        """
        The slider's own value for everything a responsive rule can change,
        by the names of ``RULE_SETTINGS``.
        """
        return {
            "slides_per_view": str(self.get_effective("slides_per_view")),
            "slides_per_group": self.slides_per_group,
            "space_between": self.get_effective("space_between"),
            "centered_slides": bool(self.get_effective("centered_slides")),
            "slides_offset_before": self.slides_offset_before,
            "slides_offset_after": self.slides_offset_after,
            "speed": self.get_effective("speed"),
            "loop": self.loop,
            "navigation": bool(self.get_effective("navigation")),
            "pagination": bool(self.pagination),
            "allow_touch_move": True,
        }

    def get_steps(self, base, fade=False):
        """
        The slider's responsive rules as ``resolve_rules()`` returns them:
        what differs from which screen width on.
        """
        rules = list(self.responsive_rules.select_related("breakpoint"))
        bands = {}
        if any(rule.applies_to != AppliesTo.LOWER for rule in rules):
            # Where a breakpoint's own screens begin depends on the others.
            bands = get_bands(Breakpoint.objects.all())
        resolved = []
        for rule in rules:
            screens = rule.get_screens(bands.get(rule.breakpoint.name))
            values = {
                name: value
                for name, value in rule.get_settings().items()
                if not (fade and RULE_SETTINGS[name].layout)
            }
            if values:
                resolved.append((screens["min_width"], screens["max_width"], values))
        return resolve_rules(base, resolved)

    def get_options(self):
        """
        The slider's settings in the shape milton's slider element expects:
        Swiper's parameter names, except for ``navigation`` and ``pagination``
        (booleans), ``paginationType`` and ``aspectRatio`` (a CSS value),
        which the element resolves itself.

        Responsive rules become Swiper's ``breakpoints``. Swiper applies a
        breakpoint from a width on and keeps what the breakpoint does not
        mention, so every breakpoint names every setting that any rule
        changes, and the values for the narrowest screens are the top level.
        """
        effect = self.get_effective("effect")
        fade = effect == self.Effect.FADE

        base = self.get_rule_base()
        if fade:
            base["slides_per_view"] = "1"
        steps = self.get_steps(base, fade)
        changed = set(steps[0][1]) if steps else set()
        first = {**base, **(steps[0][1] if steps else {})}

        def is_on(name):
            return base[name] or any(values.get(name) for _start, values in steps)

        def to_options(values):
            return {
                RULE_SETTINGS[name].option: RULE_SETTINGS[name].to_option(value)
                for name, value in values.items()
            }

        # Buttons and pagination that no screen shows are left out entirely.
        unused = {name for name in ("navigation", "pagination") if not is_on(name)}
        options = to_options(
            {
                name: value
                for name, value in first.items()
                if name not in unused and (name in changed or value != RULE_SETTINGS[name].default)
            }
        )
        options.update(
            {
                "initialSlide": max(self.initial_slide - 1, 0),
                "keyboard": self.keyboard,
            }
        )
        if fade:
            options["effect"] = "fade"
        if self.get_effective("autoplay"):
            options["autoplay"] = {"delay": self.autoplay_delay}
        if "pagination" in options:
            options["paginationType"] = self.pagination or self.Pagination.BULLETS
        ratio = self.get_aspect_ratio()
        if ratio:
            options["aspectRatio"] = f"{ratio[0]:g} / {ratio[1]:g}"
        # Announced by screen readers; {{…}} is filled in by the slider script.
        options["a11y"] = {
            "prevSlideMessage": gettext("Previous slide"),
            "nextSlideMessage": gettext("Next slide"),
            "firstSlideMessage": gettext("This is the first slide"),
            "lastSlideMessage": gettext("This is the last slide"),
            "paginationBulletMessage": gettext("Go to slide {{index}}"),
            "slideLabelMessage": gettext("{{index}} / {{slidesLength}}"),
            "itemRoleDescriptionMessage": gettext("slide"),
        }
        if len(steps) > 1:
            options["breakpoints"] = {str(start): to_options(values) for start, values in steps[1:]}
        return options


class SliderResponsiveRule(ScreensMixin):
    """
    An exception to a slider's settings on the screens of a breakpoint: one
    or more settings from ``RULE_SETTINGS``, each with another value.
    """

    slider = models.ForeignKey(
        Slider,
        on_delete=models.CASCADE,
        related_name="responsive_rules",
    )
    settings = models.JSONField(
        _("Settings"),
        default=dict,
        help_text=_("What is different on these screens."),
    )

    class Meta:
        verbose_name = _("Responsive rule")
        verbose_name_plural = _("Responsive rules")
        ordering = ["breakpoint__max_width", "applies_to"]
        constraints = [
            models.UniqueConstraint(
                fields=["slider", "breakpoint", "applies_to"], name="milton_slider_rule_unique"
            )
        ]

    def clean(self):
        super().clean()
        try:
            self.settings = clean_rule_settings(self.settings)
        except ValidationError as error:
            raise ValidationError({"settings": error}) from error

    def get_settings(self):
        """The settings that can be used: known names with valid values."""
        settings = {}
        if isinstance(self.settings, dict):
            for name, value in self.settings.items():
                try:
                    settings[name] = RULE_SETTINGS[name].clean(value)
                except (KeyError, ValidationError):
                    continue
        return settings


class Slide(ImageMixin, CaptionMixin, LinkMixin, MiltonPlugin):
    """One slide: an optional image behind content from child plugins."""

    theme = SettingChoicesField(
        _("Theme"),
        setting="MILTON_SLIDE_THEMES",
        include_blank=True,
        help_text=_("Visual theme applied to this slide."),
    )

    class Meta:
        verbose_name = _("Slide")
        verbose_name_plural = _("Slides")

    def get_short_description(self):
        if self.label:
            return self.label
        return self.image.label if self.image_id else ""
