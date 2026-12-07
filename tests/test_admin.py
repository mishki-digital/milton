"""The plugin forms as an editor meets them in the CMS."""

import html as html_module
import json
import re
from urllib.parse import urlencode

import pytest
from cms.api import add_plugin
from cms.utils.urlutils import admin_reverse

from milton.models import Row, Slider


def add_plugin_url(placeholder, plugin_type, parent=None):
    params = {
        "placeholder_id": placeholder.pk,
        "plugin_type": plugin_type,
        "plugin_language": "en",
        "plugin_position": (placeholder.get_last_plugin_position("en") or 0) + 1,
        "cms_path": "/en/",
    }
    if parent is not None:
        params["plugin_parent"] = parent.pk
    return admin_reverse("cms_placeholder_add_plugin") + "?" + urlencode(params)


@pytest.mark.parametrize(
    "plugin_type",
    [
        "SectionPlugin",
        "RowPlugin",
        "FlexPlugin",
        "ResponsiveImagePlugin",
        "CollapsiblePlugin",
        "DividerPlugin",
        "CardPlugin",
        "HeroPlugin",
        "SliderPlugin",
    ],
)
def test_add_form_renders(admin_client, placeholder, plugin_type):
    response = admin_client.get(add_plugin_url(placeholder, plugin_type))
    assert response.status_code == 200
    assert b'name="label"' in response.content


def test_column_form_renders_inside_a_row(admin_client, placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en")
    response = admin_client.get(add_plugin_url(placeholder, "ColumnPlugin", parent=row))
    assert response.status_code == 200
    assert b'name="span"' in response.content


def test_section_form_shows_themes_but_hides_the_single_type(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "SectionPlugin")).content.decode()
    assert '<select name="theme"' in html
    assert '<input type="hidden" name="section_type"' in html


# The plugin a child plugin has to be added to.
PARENTS = {
    "ColumnPlugin": "RowPlugin",
    "SlidePlugin": "SliderPlugin",
    "ResponsiveImageOverlayPlugin": "ResponsiveImagePlugin",
}


@pytest.mark.parametrize("plugin_type", sorted(PARENTS))
def test_child_plugin_form_renders_inside_its_parent(admin_client, placeholder, plugin_type):
    parent = add_plugin(placeholder, PARENTS[plugin_type], "en")
    response = admin_client.get(add_plugin_url(placeholder, plugin_type, parent=parent))
    assert response.status_code == 200
    assert b'name="label"' in response.content


@pytest.mark.parametrize(
    ("plugin_type", "setting"),
    [
        ("SectionPlugin", "MILTON_SECTION_THEMES"),
        ("RowPlugin", "MILTON_ROW_THEMES"),
        ("ColumnPlugin", "MILTON_COLUMN_THEMES"),
        ("HeroPlugin", "MILTON_HERO_THEMES"),
        ("CardPlugin", "MILTON_CARD_THEMES"),
        ("SlidePlugin", "MILTON_SLIDE_THEMES"),
        ("ResponsiveImageOverlayPlugin", "MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES"),
    ],
)
def test_theme_is_only_offered_when_themes_are_configured(
    admin_client, placeholder, settings, plugin_type, setting
):
    parent = None
    if plugin_type in PARENTS:
        parent = add_plugin(placeholder, PARENTS[plugin_type], "en")
    url = add_plugin_url(placeholder, plugin_type, parent=parent)

    setattr(settings, setting, [])
    html = admin_client.get(url).content.decode()
    assert '<input type="hidden" name="theme"' in html
    assert '<select name="theme"' not in html
    assert "Visual theme" not in html

    setattr(settings, setting, [("dark", "Dark")])
    html = admin_client.get(url).content.decode()
    assert '<select name="theme"' in html
    assert '<option value="dark">Dark</option>' in html


def test_row_theme_is_saved_through_the_form(admin_client, placeholder, settings):
    settings.MILTON_ROW_THEMES = [("dark", "Dark")]
    url = add_plugin_url(placeholder, "RowPlugin")

    admin_client.post(url, {"theme": "dark", "tag_type": "div"})

    assert Row.objects.get().theme == "dark"


def test_row_can_be_added_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "RowPlugin")
    data = {"label": "Teasers", "columns": "3", "gap": "md", "tag_type": "div"}

    response = admin_client.post(url, data)

    assert response.status_code == 200
    row = Row.objects.get()
    assert (row.label, row.columns, row.gap, row.tag_type) == ("Teasers", 3, "md", "div")


def test_row_form_rejects_too_many_columns(admin_client, placeholder):
    url = add_plugin_url(placeholder, "RowPlugin")
    response = admin_client.post(url, {"columns": "13", "tag_type": "div"})

    assert not Row.objects.exists()
    assert "Choose between 1 and 12 columns." in response.content.decode()


def test_slider_form_names_the_project_defaults(admin_client, placeholder, settings):
    settings.MILTON_SLIDER_DEFAULTS = {"autoplay": True, "slides_per_view": "3", "speed": 450}
    html = admin_client.get(add_plugin_url(placeholder, "SliderPlugin")).content.decode()

    autoplay = html[html.index('<select name="autoplay"') :]
    assert "Default (Yes)" in autoplay[: autoplay.index("</select>")]
    navigation = html[html.index('<select name="navigation"') :]
    assert "Default (Yes)" in navigation[: navigation.index("</select>")]
    centered = html[html.index('<select name="centered_slides"') :]
    assert "Default (No)" in centered[: centered.index("</select>")]
    assert '<option value="" selected>Default (3)</option>' in html
    assert 'placeholder="450"' in html


SLIDER_DATA = {
    "centered_slides": "unknown",
    "autoplay": "unknown",
    "autoplay_delay": "5000",
    "navigation": "unknown",
    "initial_slide": "1",
    "slides_per_group": "1",
    "slides_offset_before": "0",
    "slides_offset_after": "0",
}


def rules_data(*rules):
    """The rules field as the rules element submits it: ``(breakpoint, settings[, applies_to])``."""
    return {
        "responsive_rules": json.dumps(
            [
                {
                    "breakpoint": name,
                    "applies_to": applies_to[0] if applies_to else "lower",
                    "settings": settings,
                }
                for name, settings, *applies_to in rules
            ]
        )
    }


def test_slider_is_saved_with_responsive_rules(admin_client, placeholder):
    url = add_plugin_url(placeholder, "SliderPlugin")
    data = {
        **SLIDER_DATA,
        "slides_per_view": "3",
        "autoplay": "true",
        "loop": "on",
        "aspect_ratio": "16:9",
        **rules_data(
            ("xl", {"space_between": 40}, "above"),
            ("md", {"slides_per_view": "1", "navigation": False, "visibility": "hidden"}),
        ),
    }
    response = admin_client.post(url, data)

    assert response.status_code == 200
    slider = Slider.objects.get()
    assert (slider.slides_per_view, slider.autoplay, slider.navigation) == ("3", True, None)
    assert (slider.loop, slider.keyboard) == (True, False)
    # Widest breakpoint first, the settings in the order of the form.
    assert slider.responsive == [
        {"breakpoint": "xl", "applies_to": "above", "settings": {"space_between": 40}},
        {
            "breakpoint": "md",
            "applies_to": "lower",
            "settings": {"slides_per_view": "1", "navigation": False, "visibility": "hidden"},
        },
    ]


@pytest.mark.parametrize(
    ("rule_settings", "message"),
    [
        ({}, "md and lower: Add at least one setting."),
        ({"space_between": None}, "md and lower: Space between: enter a value."),
        ({"speed": 0}, "md and lower: Speed: enter 1 or more."),
        ({"slides_per_view": "9"}, "md and lower: Slides per view: enter a value."),
        ({"navigation": "yes"}, "md and lower: Navigation: enter a value."),
        ({"effect": "fade"}, "md and lower: Unknown setting: effect."),
    ],
)
def test_slider_form_rejects_a_rule_it_cannot_use(
    admin_client, placeholder, rule_settings, message
):
    url = add_plugin_url(placeholder, "SliderPlugin")
    data = {**SLIDER_DATA, **rules_data(("md", rule_settings))}

    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert message in html_module.unescape(response.content.decode())


def test_only_one_rule_is_for_the_same_screens(admin_client, placeholder):
    url = add_plugin_url(placeholder, "SliderPlugin")
    data = {
        **SLIDER_DATA,
        **rules_data(("md", {"slides_per_view": "1"}), ("md", {"space_between": 10})),
    }

    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert "md and lower: there is another rule for these screens." in (
        html_module.unescape(response.content.decode())
    )


def test_slider_form_hides_settings_that_depend_on_another(admin_client, placeholder, settings):
    url = add_plugin_url(placeholder, "SliderPlugin")

    def conditions(html):
        found = {}
        for tag in re.findall(r"<(?:input|select)[^>]*data-milton-show-when=[^>]*>", html):
            name = re.search(r'name="([^"]+)"', tag).group(1)
            raw = re.search(r'data-milton-show-when="([^"]+)"', tag).group(1)
            found[name] = json.loads(html_module.unescape(raw))
        return found

    html = admin_client.get(url).content.decode()
    # An empty field follows the default: sliding, and no autoplay.
    assert conditions(html) == {
        **{
            name: {"field": "effect", "values": ["slide", ""]}
            for name in (
                "slides_per_view",
                "slides_per_group",
                "space_between",
                "centered_slides",
                "slides_offset_before",
                "slides_offset_after",
            )
        },
        "autoplay_delay": {"field": "autoplay", "values": ["true"]},
    }
    # The script that does the hiding, and the element for the rules.
    assert '<script src="/static/milton/milton-admin.js" type="module"></script>' in html
    assert 'href="/static/milton/milton-admin.css"' in html
    assert "<milton-responsive-rules>" in html

    settings.MILTON_SLIDER_DEFAULTS = {"effect": "fade", "autoplay": True}
    found = conditions(admin_client.get(url).content.decode())
    assert found["space_between"] == {"field": "effect", "values": ["slide"]}
    assert found["autoplay_delay"] == {"field": "autoplay", "values": ["true", "unknown"]}


def test_slider_form_groups_its_settings(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "SliderPlugin")).content.decode()

    headings = re.findall(r"<h2[^>]*>\s*([^<]+?)\s*</h2>", html)
    assert headings == [
        "Slides",
        "Autoplay",
        "Controls",
        "Advanced settings",
        "Responsive rules",
    ]


def rules_schema(html):
    script = re.search(
        r"<milton-responsive-rules>.*?<script type=\"application/json\">(.*?)</script>", html, re.S
    )
    return json.loads(script.group(1))


def test_slider_rules_offer_what_swiper_can_change(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "SliderPlugin")).content.decode()

    schema = rules_schema(html)
    assert [setting["name"] for setting in schema["settings"]] == [
        "slides_per_view",
        "slides_per_group",
        "space_between",
        "centered_slides",
        "slides_offset_before",
        "slides_offset_after",
        "speed",
        "loop",
        "navigation",
        "pagination",
        "allow_touch_move",
        "visibility",
    ]
    by_name = {setting["name"]: setting for setting in schema["settings"]}
    assert by_name["slides_per_view"]["choices"][:2] == [["auto", "Auto"], ["1", "1"]]
    assert by_name["space_between"] == {
        "name": "space_between",
        "label": "Space between",
        "kind": "number",
        "choices": [],
        "unit": "px",
        "minimum": 0,
        "maximum": None,
    }
    assert by_name["navigation"]["kind"] == "boolean"


def test_slider_form_rejects_an_unreadable_aspect_ratio(admin_client, placeholder):
    url = add_plugin_url(placeholder, "SliderPlugin")
    data = {**SLIDER_DATA, "aspect_ratio": "wide"}
    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert "Write the aspect ratio as width:height" in response.content.decode()
