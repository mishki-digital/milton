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
        "MiltonSectionPlugin",
        "MiltonRowPlugin",
        "MiltonFlexPlugin",
        "MiltonPicturePlugin",
        "MiltonCollapsiblePlugin",
        "MiltonDividerPlugin",
        "MiltonCardPlugin",
        "MiltonHeroPlugin",
        "MiltonSliderPlugin",
    ],
)
def test_add_form_renders(admin_client, placeholder, plugin_type):
    response = admin_client.get(add_plugin_url(placeholder, plugin_type))
    assert response.status_code == 200
    assert b'name="label"' in response.content


def test_column_form_renders_inside_a_row(admin_client, placeholder):
    row = add_plugin(placeholder, "MiltonRowPlugin", "en")
    response = admin_client.get(add_plugin_url(placeholder, "MiltonColumnPlugin", parent=row))
    assert response.status_code == 200
    assert b'name="span"' in response.content


def test_section_form_shows_themes_but_hides_the_single_type(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "MiltonSectionPlugin")).content.decode()
    assert '<select name="theme"' in html
    assert '<input type="hidden" name="section_type"' in html


# The plugin a child plugin has to be added to.
PARENTS = {
    "MiltonColumnPlugin": "MiltonRowPlugin",
    "MiltonSlidePlugin": "MiltonSliderPlugin",
    "MiltonPictureOverlayPlugin": "MiltonPicturePlugin",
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
        ("MiltonSectionPlugin", "MILTON_SECTION_THEMES"),
        ("MiltonRowPlugin", "MILTON_ROW_THEMES"),
        ("MiltonColumnPlugin", "MILTON_COLUMN_THEMES"),
        ("MiltonHeroPlugin", "MILTON_HERO_THEMES"),
        ("MiltonCardPlugin", "MILTON_CARD_THEMES"),
        ("MiltonSlidePlugin", "MILTON_SLIDE_THEMES"),
        ("MiltonPictureOverlayPlugin", "MILTON_PICTURE_OVERLAY_THEMES"),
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
    url = add_plugin_url(placeholder, "MiltonRowPlugin")

    admin_client.post(url, {"theme": "dark", "tag_type": "div"})

    assert Row.objects.get().theme == "dark"


def test_row_can_be_added_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonRowPlugin")
    data = {"label": "Teasers", "columns": "3", "gap": "md", "tag_type": "div"}

    response = admin_client.post(url, data)

    assert response.status_code == 200
    row = Row.objects.get()
    assert (row.label, row.columns, row.gap, row.tag_type) == ("Teasers", 3, "md", "div")


def test_row_form_rejects_too_many_columns(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonRowPlugin")
    response = admin_client.post(url, {"columns": "13", "tag_type": "div"})

    assert not Row.objects.exists()
    assert "Choose between 1 and 12 columns." in response.content.decode()


def test_slider_form_names_the_project_defaults(admin_client, placeholder, settings):
    settings.MILTON_SLIDER_DEFAULTS = {"autoplay": True, "slides_per_view": "3", "speed": 450}
    html = admin_client.get(add_plugin_url(placeholder, "MiltonSliderPlugin")).content.decode()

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
    "responsive_rules-TOTAL_FORMS": "0",
    "responsive_rules-INITIAL_FORMS": "0",
    "responsive_rules-MIN_NUM_FORMS": "0",
    "responsive_rules-MAX_NUM_FORMS": "1000",
}


def rule_data(index, breakpoint, settings, applies_to="lower"):
    return {
        "responsive_rules-TOTAL_FORMS": str(index + 1),
        f"responsive_rules-{index}-breakpoint": str(breakpoint.pk),
        f"responsive_rules-{index}-applies_to": applies_to,
        f"responsive_rules-{index}-settings": json.dumps(settings),
    }


def test_slider_is_saved_with_responsive_rules(admin_client, placeholder, breakpoints):
    url = add_plugin_url(placeholder, "MiltonSliderPlugin")
    html = admin_client.get(url).content.decode()
    md, xl = breakpoints["md"], breakpoints["xl"]
    # By name, with its own screens, and a plain select: without the admin's
    # buttons for adding a breakpoint.
    assert f'<option value="{md.pk}">md (481 to 768 px)</option>' in html
    assert "add_id_responsive_rules" not in html
    assert '<option value="lower" selected>and lower</option>' in html
    for heading in ("Breakpoint", "Applies to", "Settings"):
        assert f">{heading}" in html

    data = {
        **SLIDER_DATA,
        "slides_per_view": "3",
        "autoplay": "true",
        "loop": "on",
        "aspect_ratio": "16:9",
        **rule_data(0, md, {"slides_per_view": "1", "navigation": False}),
        **rule_data(1, xl, {"space_between": 40}, "above"),
    }
    response = admin_client.post(url, data)

    assert response.status_code == 200
    slider = Slider.objects.get()
    assert (slider.slides_per_view, slider.autoplay, slider.navigation) == ("3", True, None)
    assert (slider.loop, slider.keyboard) == (True, False)
    assert [(str(rule), rule.settings) for rule in slider.responsive_rules.all()] == [
        ("md and lower", {"slides_per_view": "1", "navigation": False}),
        ("xl and above", {"space_between": 40}),
    ]


@pytest.mark.parametrize(
    ("rule", "message"),
    [
        ({}, "Add at least one setting."),
        ({"space_between": None}, "Space between: enter a value."),
        ({"speed": 0}, "Speed: enter 1 or more."),
        ({"slides_per_view": "9"}, "Slides per view: enter a value."),
        ({"navigation": "yes"}, "Navigation: enter a value."),
        ({"effect": "fade"}, "Unknown setting: effect."),
    ],
)
def test_slider_form_rejects_a_rule_it_cannot_use(
    admin_client, placeholder, breakpoints, rule, message
):
    url = add_plugin_url(placeholder, "MiltonSliderPlugin")
    data = {**SLIDER_DATA, **rule_data(0, breakpoints["md"], rule)}

    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert message in html_module.unescape(response.content.decode())


def test_a_slider_has_one_rule_for_a_breakpoint_and_what_it_applies_to(
    admin_client, placeholder, breakpoints
):
    url = add_plugin_url(placeholder, "MiltonSliderPlugin")
    md = breakpoints["md"]
    data = {
        **SLIDER_DATA,
        **rule_data(0, md, {"slides_per_view": "1"}),
        **rule_data(1, md, {"space_between": 10}),
    }

    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert "Please correct the duplicate data for breakpoint and applies_to" in (
        html_module.unescape(response.content.decode())
    )


def test_slider_form_hides_settings_that_depend_on_another(admin_client, placeholder, settings):
    url = add_plugin_url(placeholder, "MiltonSliderPlugin")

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
    # The script that does the hiding, and the element for a rule's settings.
    assert '<script src="/static/milton/milton-admin.js" type="module"></script>' in html
    assert 'href="/static/milton/milton-admin.css"' in html
    assert "<milton-rule-settings>" in html

    settings.MILTON_SLIDER_DEFAULTS = {"effect": "fade", "autoplay": True}
    found = conditions(admin_client.get(url).content.decode())
    assert found["space_between"] == {"field": "effect", "values": ["slide"]}
    assert found["autoplay_delay"] == {"field": "autoplay", "values": ["true", "unknown"]}


def test_slider_form_groups_its_settings(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "MiltonSliderPlugin")).content.decode()

    headings = re.findall(r"<h2[^>]*>\s*([^<]+?)\s*</h2>", html)
    assert headings == [
        "Slides",
        "Autoplay",
        "Controls",
        "Advanced settings",
        # The visibility on each breakpoint, which every plugin has, under
        # another name here: the table below it has the rules.
        "Visibility",
        "Responsive rules",
    ]


def test_rule_settings_widget_lists_what_a_rule_can_change(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "MiltonSliderPlugin")).content.decode()

    script = re.search(
        r"<milton-rule-settings>.*?<script type=\"application/json\">(.*?)</script>", html, re.S
    )
    schema = json.loads(script.group(1))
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
    }
    assert by_name["navigation"]["kind"] == "boolean"
    assert schema["labels"]["add"] == "Add setting"
    # A new line starts without settings.
    assert re.search(r"<textarea[^>]*__prefix__-settings[^>]*>\s*\{\}</textarea>", html)


def test_slider_form_rejects_an_unreadable_aspect_ratio(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonSliderPlugin")
    data = {**SLIDER_DATA, "aspect_ratio": "wide"}
    response = admin_client.post(url, data)

    assert not Slider.objects.exists()
    assert "Write the aspect ratio as width:height" in response.content.decode()
