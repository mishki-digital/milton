"""Responsive rules: stored per breakpoint, edited in the plugin form, rendered as classes."""

import re

from cms.api import add_plugin
from cms.utils.plugins import copy_plugins_to_placeholder
from cms.utils.urlutils import admin_reverse

from milton.checks import check_settings
from milton.models import Breakpoint, Column, Divider, Row

from .test_admin import add_plugin_url


def edit_plugin_url(plugin):
    return admin_reverse("cms_placeholder_edit_plugin", args=[plugin.pk]) + "?cms_path=/en/"


def open_fieldsets(html):
    """Headings of the rule fieldsets that are not collapsed."""
    headings = []
    for fieldset in html.split("<fieldset")[1:]:
        heading = re.search(r"<h2[^>]*>(Screens up to [^<]+|Responsive rules)</h2>", fieldset)
        if heading and "<details" not in fieldset:
            headings.append(heading.group(1))
    return headings


def test_breakpoints_setting_is_checked(settings):
    settings.MILTON_BREAKPOINTS = (480, 768)
    assert {message.id for message in check_settings(None)} == {"milton.E008"}

    settings.MILTON_BREAKPOINTS = {"Tablet-wide": 768, "sm": "480"}
    assert [message.id for message in check_settings(None)] == ["milton.E008", "milton.E008"]

    settings.MILTON_BREAKPOINTS = {}
    assert check_settings(None) == []


def test_rules_render_as_classes_widest_breakpoint_first(placeholder, render_page):
    row = add_plugin(
        placeholder,
        "MiltonRowPlugin",
        "en",
        columns=4,
        responsive={
            "sm": {"columns": 1, "reverse": True, "visibility": "hidden"},
            "lg": {"columns": 2, "gap": "sm"},
        },
    )
    add_plugin(
        placeholder,
        "MiltonColumnPlugin",
        "en",
        target=row,
        span=2,
        offset=1,
        responsive={"md": {"span": 4, "offset": 0, "align": "center"}},
    )

    html = render_page()

    assert (
        '<div class="milton-row milton-row--columns-4 milton-row--keep-columns '
        "milton-row--lg-columns-2 milton-row--lg-gap-sm "
        'milton-row--sm-columns-1 milton-row--sm-reverse milton-hidden--sm">' in html
    )
    assert (
        '<div class="milton-column milton-column--span-2 milton-column--offset-1 '
        'milton-column--md-span-4 milton-column--md-offset-0 milton-column--md-align-center">'
        in html
    )


def test_row_only_gives_up_stacking_when_a_rule_sets_columns(placeholder, render_page):
    add_plugin(placeholder, "MiltonRowPlugin", "en", responsive={"sm": {"gap": "none"}})

    html = render_page()

    assert '<div class="milton-row milton-row--sm-gap-none">' in html


def test_boolean_and_bare_modifiers(placeholder, render_page, make_image):
    add_plugin(
        placeholder,
        "MiltonFlexPlugin",
        "en",
        wrap=True,
        responsive={"md": {"direction": "column", "wrap": False}, "sm": {"direction": "row"}},
    )
    picture = add_plugin(placeholder, "MiltonPicturePlugin", "en", image=make_image())
    add_plugin(
        placeholder,
        "MiltonPictureOverlayPlugin",
        "en",
        target=picture,
        responsive={"sm": {"placement": "bottom-center"}},
    )
    add_plugin(
        placeholder,
        "MiltonHeroPlugin",
        "en",
        full_height=True,
        responsive={"md": {"full_height": False}},
    )

    html = render_page()

    assert (
        '<div class="milton-flex milton-flex--wrap '
        'milton-flex--md-column milton-flex--md-no-wrap milton-flex--sm-row">' in html
    )
    assert "milton-picture-overlay--center milton-picture-overlay--sm-bottom-center" in html
    assert "milton-hero--full-height milton-hero--md-no-full-height" in html


def test_visibility_classes_are_shared_by_all_plugins(placeholder, render_page):
    add_plugin(
        placeholder,
        "MiltonDividerPlugin",
        "en",
        responsive={"md": {"visibility": "only"}, "sm": {"visibility": "hidden"}},
    )

    html = render_page()

    assert '<hr class="milton-divider milton-only--md milton-hidden--sm">' in html


def test_rules_for_unknown_breakpoints_and_fields_are_ignored(placeholder, render_page, settings):
    settings.MILTON_BREAKPOINTS = {"phone": 600}
    add_plugin(
        placeholder,
        "MiltonRowPlugin",
        "en",
        responsive={"tablet": {"columns": 2}, "phone": {"span": 3, "gap": "lg"}},
    )

    html = render_page()

    assert '<div class="milton-row milton-row--phone-gap-lg">' in html


def test_row_form_offers_every_breakpoint_widest_first(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "MiltonRowPlugin")).content.decode()

    positions = [
        html.index(f"Screens up to {width} px ({name})")
        for name, width in (("xl", 1440), ("lg", 1024), ("md", 768), ("sm", 480))
    ]
    assert positions == sorted(positions)
    # The number field is as narrow as the field it overrides.
    assert re.search(r'<input type="number" name="responsive__md__columns"[^>]*vIntegerField', html)
    assert '<select name="responsive__md__gap"' in html
    assert '<select name="responsive__md__reverse"' in html
    assert '<select name="responsive__md__visibility"' in html
    assert '<option value="" selected>As on larger screens</option>' in html
    # Fields of the row that are not layout stay out of the rules.
    assert "responsive__md__theme" not in html
    assert "responsive__md__tag_type" not in html


def test_plugin_without_responsive_fields_gets_one_fieldset(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "MiltonDividerPlugin")).content.decode()

    assert "Responsive rules" in html
    assert html.count("Screens up to 768 px (md)") == 1
    assert '<select name="responsive__md__visibility"' in html
    assert '<option value="hidden">Hide on these screens</option>' in html
    assert '<option value="only">Show only on these screens</option>' in html


def test_forms_have_no_rules_without_breakpoints(admin_client, placeholder, settings):
    settings.MILTON_BREAKPOINTS = {}
    Breakpoint.objects.all().delete()

    html = admin_client.get(add_plugin_url(placeholder, "MiltonRowPlugin")).content.decode()

    assert 'name="label"' in html
    assert "responsive__" not in html
    assert "Screens up to" not in html


def test_rules_are_saved_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonRowPlugin")
    data = {
        "columns": "4",
        "tag_type": "div",
        "responsive__lg__columns": "2",
        "responsive__sm__columns": "1",
        "responsive__sm__gap": "none",
        "responsive__sm__reverse": "no",
        "responsive__sm__visibility": "hidden",
    }

    response = admin_client.post(url, data)

    assert response.status_code == 200
    assert Row.objects.get().responsive == {
        "lg": {"columns": 2},
        "sm": {"columns": 1, "gap": "none", "reverse": False, "visibility": "hidden"},
    }


def test_edit_form_shows_stored_rules_and_clears_them(admin_client, placeholder):
    row = add_plugin(
        placeholder,
        "MiltonRowPlugin",
        "en",
        columns=3,
        responsive={"md": {"columns": 2, "reverse": True}},
    )
    url = edit_plugin_url(row)

    html = admin_client.get(url).content.decode()

    assert 'name="responsive__md__columns" value="2"' in html
    # Only the breakpoint that has rules is open.
    assert open_fieldsets(html) == ["Screens up to 768 px (md)"]
    reverse = html[html.index('<select name="responsive__md__reverse"') :]
    assert '<option value="yes" selected>Yes</option>' in reverse[: reverse.index("</select>")]

    response = admin_client.post(url, {"columns": "3", "tag_type": "div"})

    assert response.status_code == 200
    row.refresh_from_db()
    assert row.responsive == {}


def test_divider_visibility_is_saved_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonDividerPlugin")

    admin_client.post(url, {"responsive__sm__visibility": "only"})

    assert Divider.objects.get().responsive == {"sm": {"visibility": "only"}}


def test_a_rule_cannot_ask_for_more_columns_than_the_grid_has(admin_client, placeholder):
    url = add_plugin_url(placeholder, "MiltonRowPlugin")
    data = {"columns": "4", "tag_type": "div", "responsive__md__columns": "13"}

    response = admin_client.post(url, data)

    assert not Row.objects.exists()
    html = response.content.decode()
    assert "Choose between 1 and 12 columns." in html
    # The rule with the error is not left folded away.
    assert open_fieldsets(html) == ["Screens up to 768 px (md)"]


def test_column_rules_are_validated_together_with_wider_rules(admin_client, placeholder):
    row = add_plugin(placeholder, "MiltonRowPlugin", "en")
    url = add_plugin_url(placeholder, "MiltonColumnPlugin", parent=row)
    # Width 4 and offset 2 fit; width 11 from the lg rule and offset 2 do not.
    data = {"span": "4", "offset": "2", "tag_type": "div", "responsive__lg__span": "11"}

    response = admin_client.post(url, data)

    assert not Column.objects.exists()
    html = response.content.decode()
    assert "Offset and width together exceed the 12 grid columns." in html

    data["responsive__lg__offset"] = "0"
    admin_client.post(url, data)

    assert Column.objects.get().responsive == {"lg": {"span": 11, "offset": 0}}


def test_rules_are_copied_with_the_plugin(placeholder):
    row = add_plugin(placeholder, "MiltonRowPlugin", "en", responsive={"md": {"columns": 2}})

    copy_plugins_to_placeholder([row], placeholder, language="en")

    copy = Row.objects.exclude(pk=row.pk).get()
    assert copy.responsive == {"md": {"columns": 2}}
