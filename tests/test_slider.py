import json
import re

import pytest
from cms.api import add_plugin
from cms.utils.plugins import copy_plugins_to_placeholder
from django.core.exceptions import ValidationError

from milton.checks import check_settings
from milton.helpers import parse_aspect_ratio
from milton.models import Breakpoint, Slider
from milton.models.slider import RULE_SETTINGS, resolve_rules


def rendered_options(html):
    script = re.search(r'<script type="application/json">(.*?)</script>', html, re.S)
    return json.loads(script.group(1))


@pytest.fixture
def slider(placeholder):
    return add_plugin(placeholder, "SliderPlugin", "en")


def make_rule(slider, breakpoint, applies_to="lower", **settings):
    rule = {"breakpoint": breakpoint.name, "applies_to": applies_to, "settings": settings}
    slider.responsive = [*slider.responsive, rule]
    slider.save()


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("16:9", (16, 9)),
        ("4/3", (4, 3)),
        (" 1.5 ", (1.5, 1)),
        ("", None),
        ("wide", None),
        ("16:0", None),
    ],
)
def test_parse_aspect_ratio(value, expected):
    assert parse_aspect_ratio(value) == expected


def test_options_follow_the_defaults(slider):
    options = slider.get_options()
    a11y = options.pop("a11y")

    assert options == {
        "slidesPerView": 1,
        "spaceBetween": 0,
        "slidesOffsetBefore": 0,
        "slidesOffsetAfter": 0,
        "speed": 300,
        "loop": True,
        "centeredSlides": False,
        "initialSlide": 0,
        "keyboard": True,
        "navigation": True,
    }
    assert a11y["paginationBulletMessage"] == "Go to slide {{index}}"


def test_project_defaults_and_editor_values(slider, settings):
    settings.MILTON_SLIDER_DEFAULTS = {"autoplay": True, "space_between": 30, "navigation": False}
    slider.slides_per_view = "auto"
    slider.speed = 800
    slider.autoplay_delay = 4000
    slider.pagination = "fraction"
    slider.initial_slide = 3
    slider.loop = False

    options = slider.get_options()

    assert options["slidesPerView"] == "auto"
    assert options["spaceBetween"] == 30
    assert options["speed"] == 800
    assert options["autoplay"] == {"delay": 4000}
    assert (options["pagination"], options["paginationType"]) == (True, "fraction")
    assert options["initialSlide"] == 2
    assert options["loop"] is False
    assert "navigation" not in options

    # An editor's explicit "no" beats the project default.
    slider.autoplay = False
    assert "autoplay" not in slider.get_options()


def test_fade_shows_one_slide(slider, breakpoints):
    slider.effect = "fade"
    slider.slides_per_view = "3"
    make_rule(slider, breakpoints["md"], slides_per_view="2", space_between=10, speed=500)

    options = slider.get_options()

    assert options["effect"] == "fade"
    assert options["slidesPerView"] == 1
    # Of a rule, only what means something while fading is used.
    assert options["speed"] == 500
    assert options["breakpoints"] == {"769": {"speed": 300}}


def test_rules_and_lower_become_swiper_breakpoints(slider, breakpoints):
    slider.slides_per_view = "4"
    slider.space_between = 40
    make_rule(slider, breakpoints["lg"], slides_per_view="2")
    make_rule(slider, breakpoints["sm"], slides_per_view="1", space_between=10)

    options = slider.get_options()

    # Swiper's top level is the smallest screen: the narrowest rule.
    assert (options["slidesPerView"], options["spaceBetween"]) == (1, 10)
    # Each breakpoint names everything a rule changes, because Swiper keeps
    # what a breakpoint does not mention. The slider's own values come back
    # above the widest rule.
    assert options["breakpoints"] == {
        "481": {"slidesPerView": 2, "spaceBetween": 40},
        "1025": {"slidesPerView": 4, "spaceBetween": 40},
    }


def test_a_rule_reaches_as_far_as_it_applies(slider, breakpoints):
    slider.slides_per_view = "3"
    make_rule(slider, breakpoints["md"], "lower", space_between=10)
    make_rule(slider, breakpoints["md"], "only", slides_per_view="2")
    make_rule(slider, breakpoints["xl"], "above", slides_per_view="5", loop=False)

    options = slider.get_options()

    # md is 481 to 768 pixels, xl begins at 1025.
    assert (options["slidesPerView"], options["spaceBetween"], options["loop"]) == (3, 10, True)
    assert options["breakpoints"] == {
        "481": {"slidesPerView": 2, "spaceBetween": 10, "loop": True},
        "769": {"slidesPerView": 3, "spaceBetween": 0, "loop": True},
        "1025": {"slidesPerView": 5, "spaceBetween": 0, "loop": False},
    }


def test_an_editors_breakpoint_moves_where_the_next_one_begins(slider, breakpoints):
    make_rule(slider, breakpoints["lg"], "above", slides_per_view="4")
    assert list(slider.get_options()["breakpoints"]) == ["769"]

    Breakpoint.objects.create(name="tablet", max_width=900)
    # Read again: a plugin object reads the breakpoints once.
    assert list(Slider.objects.get().get_options()["breakpoints"]) == ["901"]


def test_the_most_specific_rule_counts_for_each_setting():
    base = {"slides_per_view": "4", "space_between": 0, "speed": 300}
    rules = [
        (None, 1024, {"slides_per_view": "3", "space_between": 30}),  # lg and lower
        (None, 480, {"slides_per_view": "1"}),  # sm and lower
        (481, None, {"space_between": 20}),  # md and above
        (481, 768, {"slides_per_view": "2"}),  # md only
    ]

    assert resolve_rules(base, rules) == [
        # "And lower" is more specific than "and above", and the narrowest
        # "and lower" more specific than a wider one; "only" beats both.
        # What a rule does not set comes from the next rule that applies.
        (0, {"slides_per_view": "1", "space_between": 30}),
        (481, {"slides_per_view": "2", "space_between": 30}),
        (769, {"slides_per_view": "3", "space_between": 30}),
        (1025, {"slides_per_view": "4", "space_between": 20}),
    ]
    # Whatever order they are in.
    assert resolve_rules(base, rules[::-1]) == resolve_rules(base, rules)
    # Speed is left out: no rule changes it.
    assert resolve_rules(base, []) == [(0, {})]


def test_screens_with_the_same_values_are_one_step():
    base = {"space_between": 0}
    rules = [(None, 480, {"space_between": 10}), (481, 768, {"space_between": 10})]

    assert resolve_rules(base, rules) == [(0, {"space_between": 10}), (769, {"space_between": 0})]


def test_buttons_and_pagination_can_differ_by_screen(placeholder, render_page, breakpoints):
    slider = add_plugin(placeholder, "SliderPlugin", "en", navigation=False)
    add_plugin(placeholder, "SlidePlugin", "en", target=slider)
    make_rule(slider, breakpoints["lg"], "above", navigation=True, pagination=True)

    html = render_page()
    options = rendered_options(html)

    # Off on small screens, but in the page for the screens that show them.
    assert (options["navigation"], options["pagination"]) == (False, False)
    assert options["paginationType"] == "bullets"
    assert options["breakpoints"] == {"769": {"navigation": True, "pagination": True}}
    assert 'class="slider-button slider-button-prev"' in html
    assert '<div class="slider-pagination"></div>' in html


def test_controls_no_screen_shows_are_left_out(slider, breakpoints):
    slider.navigation = False
    make_rule(slider, breakpoints["md"], navigation=False, pagination=False)

    options = slider.get_options()

    assert "navigation" not in options
    assert "pagination" not in options
    assert "paginationType" not in options
    assert "breakpoints" not in options


def test_settings_swiper_has_by_itself_are_only_written_when_changed(slider, breakpoints):
    assert "slidesPerGroup" not in slider.get_options()
    assert "allowTouchMove" not in slider.get_options()

    slider.slides_per_group = 2
    assert slider.get_options()["slidesPerGroup"] == 2

    make_rule(slider, breakpoints["md"], allow_touch_move=False)
    options = slider.get_options()
    assert options["allowTouchMove"] is False
    assert options["breakpoints"] == {"769": {"allowTouchMove": True}}


def test_rules_cost_no_query_or_one(slider, breakpoints, django_assert_num_queries):
    with django_assert_num_queries(0):
        slider.get_options()

    make_rule(slider, breakpoints["md"], slides_per_view="2")
    slider = Slider.objects.get()
    with django_assert_num_queries(0):
        slider.get_options()

    # Where its own screens begin depends on the other breakpoints.
    make_rule(slider, breakpoints["md"], "above", space_between=10)
    slider = Slider.objects.get()
    with django_assert_num_queries(1):
        slider.get_options()


def test_rule_settings_clean_their_values():
    assert RULE_SETTINGS["speed"].clean("500") == 500
    assert RULE_SETTINGS["navigation"].clean(False) is False
    assert RULE_SETTINGS["slides_per_view"].clean("auto") == "auto"

    for name, value in (("speed", True), ("speed", 1.5), ("speed", 0), ("loop", 1)):
        with pytest.raises(ValidationError):
            RULE_SETTINGS[name].clean(value)


def test_values_a_rule_cannot_have_are_not_used(slider, breakpoints):
    # Stored before a setting went away, or by hand.
    make_rule(slider, breakpoints["md"], speed=400, direction="vertical", loop="yes")

    assert slider.get_options()["breakpoints"] == {"769": {"speed": 300}}


def test_visibility_of_a_slider_is_css_and_not_an_option(placeholder, render_page, breakpoints):
    slider = add_plugin(placeholder, "SliderPlugin", "en")
    make_rule(slider, breakpoints["md"], visibility="hidden", speed=500)

    html = render_page()

    assert "breakpoints" in rendered_options(html)
    assert "visibility" not in json.dumps(rendered_options(html))
    assert re.search(r"@media \(width <= 768px\)\{\.rules-\w+\.slider\{display: none", html)


def test_every_rule_setting_has_a_base_value(slider):
    assert set(slider.get_rule_base()) == set(RULE_SETTINGS)


def test_aspect_ratio_is_validated(slider):
    slider.aspect_ratio = "16:9"
    slider.clean()
    assert slider.get_options()["aspectRatio"] == "16 / 9"

    slider.aspect_ratio = "wide"
    with pytest.raises(ValidationError) as error:
        slider.clean()
    assert "aspect_ratio" in error.value.message_dict


def test_copying_a_slider_copies_its_rules(placeholder, slider, breakpoints):
    make_rule(slider, breakpoints["md"], "only", slides_per_view="2")

    copy_plugins_to_placeholder([slider], placeholder, language="en")

    copy = Slider.objects.exclude(pk=slider.pk).get()
    assert copy.responsive == slider.responsive


def test_slider_markup(placeholder, render_page, make_image, settings):
    settings.MILTON_SLIDE_THEMES = [("dark", "Dark")]
    slider = add_plugin(
        placeholder,
        "SliderPlugin",
        "en",
        aspect_ratio="2:1",
        pagination="bullets",
        attributes={"class": "custom"},
    )
    first = add_plugin(
        placeholder,
        "SlidePlugin",
        "en",
        target=slider,
        image=make_image(1600, 1200, default_caption="Stock"),
        theme="dark",
        link={"external_link": "https://example.com/"},
    )
    add_plugin(placeholder, "FlexPlugin", "en", target=first, attributes={"id": "on-slide"})
    add_plugin(placeholder, "SlidePlugin", "en", target=slider, image=make_image(800, 800))

    html = render_page()

    assert (
        '<milton-slider aria-label="Slider" aria-roledescription="carousel" '
        'class="slider slider-aspect-ratio custom" role="region">' in html
    )
    assert '<div class="swiper slider-viewport">' in html
    assert '<div class="slide slide-theme-dark swiper-slide">' in html
    assert html.count("swiper-slide") == 2
    assert '<a class="slide-link" href="https://example.com/">' in html
    assert '<figcaption class="slide-caption">Stock</figcaption>' in html
    assert html.index("slide-content") < html.index('id="on-slide"')
    assert 'class="slider-button slider-button-prev"' in html
    assert 'class="slider-button slider-button-next"' in html
    assert '<div class="slider-pagination"></div>' in html
    assert html.count('src="/static/milton/milton.js"') == 1

    # Slide images are cropped to the slider's shape; only the first loads eagerly.
    images = re.findall(r"<img [^>]*slide-image[^>]*>", html)
    assert len(images) == 2
    assert 'width="1600" height="800"' in images[0] and 'loading="eager"' in images[0]
    assert 'width="800" height="400"' in images[1] and 'loading="lazy"' in images[1]

    options = rendered_options(html)
    assert options["aspectRatio"] == "2 / 1"
    assert (options["pagination"], options["paginationType"]) == (True, "bullets")


def test_slider_without_controls(placeholder, render_page, settings):
    settings.MILTON_SLIDER_DEFAULTS = {"navigation": False}
    slider = add_plugin(placeholder, "SliderPlugin", "en")
    add_plugin(placeholder, "SlidePlugin", "en", target=slider)

    html = render_page()

    assert '<milton-slider aria-label="Slider" aria-roledescription="carousel" ' in html
    assert "slider-button" not in html
    assert "slider-pagination" not in html
    assert "slide-media" not in html


def test_slide_images_use_the_sliders_size_set(placeholder, render_page, make_image):
    slider = add_plugin(placeholder, "SliderPlugin", "en", size_set="square")
    add_plugin(placeholder, "SlidePlugin", "en", target=slider, image=make_image(1600, 1200))

    assert 'width="600" height="600"' in render_page()


def test_slider_defaults_are_checked(settings):
    settings.MILTON_SLIDER_DEFAULTS = {"autoplay": True, "speeed": 200}
    messages = [message for message in check_settings(None) if message.id == "milton.E007"]

    assert len(messages) == 1
    assert "speeed" in messages[0].msg


def test_slider_str(slider):
    assert Slider.objects.get().get_short_description() == "1 per view"


def test_the_built_assets_know_the_rules():
    """The files in static/ are built from frontend/; they must not lag behind."""
    from pathlib import Path

    import milton

    static = Path(milton.__file__).parent / "static" / "milton"
    # Hides the buttons and the pagination where a rule switches them off.
    assert "swiper-navigation-disabled" in (static / "milton.css").read_text()
    assert "swiper-pagination-disabled" in (static / "milton.css").read_text()
    assert "paginationType" in "".join(
        chunk.read_text(encoding="utf-8") for chunk in (static / "chunks").glob("swiper-*.js")
    )
    # The admin's side: the element for the rules and the hiding.
    assert "milton-responsive-rules" in (static / "milton-admin.js").read_text(encoding="utf-8")
    assert "milton-admin-hidden" in (static / "milton-admin.css").read_text()
