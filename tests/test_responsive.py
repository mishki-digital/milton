"""Responsive rules: a list on the plugin, edited in one field, written into the page as CSS."""

import importlib
import json
import re

import pytest
from cms.api import add_plugin
from cms.utils.plugins import copy_plugins_to_placeholder
from cms.utils.urlutils import admin_reverse
from django.core.management import CommandError, call_command

from milton.checks import check_settings
from milton.models import Breakpoint, Column, Divider, Row
from milton.responsive import make_rules, parse_rules, resolve
from milton.scss import build_scss

from .test_admin import add_plugin_url, rules_schema


def edit_plugin_url(plugin):
    return admin_reverse("cms_placeholder_edit_plugin", args=[plugin.pk]) + "?cms_path=/en/"


def rule(name, settings, applies_to="lower"):
    return {"breakpoint": name, "applies_to": applies_to, "settings": settings}


def styles(html):
    """The CSS milton wrote into the page, in one string."""
    return "".join(re.findall(r"<style>(.+?)</style>", html))


def scoped(css):
    """The CSS with every scope written as ``S``."""
    return re.sub(r"rules-[0-9a-f]{8}", "S", css)


def rules_field_is_open(html):
    """Whether the fieldset of the rules is shown open."""
    fieldset = html[
        html.index('name="responsive_rules"') - 2000 : html.index('name="responsive_rules"')
    ]
    return "<details" not in fieldset.rsplit("<fieldset", 1)[-1]


def test_breakpoints_setting_is_checked(settings):
    settings.MILTON_BREAKPOINTS = (480, 768)
    assert {message.id for message in check_settings(None)} == {"milton.E008"}

    settings.MILTON_BREAKPOINTS = {"Tablet-wide": 768, "sm": "480"}
    assert [message.id for message in check_settings(None)] == ["milton.E008", "milton.E008"]

    settings.MILTON_BREAKPOINTS = {}
    assert check_settings(None) == []


# Rendering


def test_rules_are_written_into_the_page_for_the_plugin(placeholder, render_page):
    add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        columns=4,
        responsive=[
            rule("lg", {"columns": 2, "gap": "sm"}),
            rule("sm", {"columns": 1, "visibility": "hidden"}),
        ],
    )

    html = render_page()

    scope = re.search(r'<div class="row row-columns-4 row-keep-columns (rules-[0-9a-f]{8})">', html)
    assert scope
    columns = "{grid-auto-flow: row; grid-template-columns: repeat(%s, minmax(0, 1fr))}"
    assert scoped(styles(html)) == (
        # The narrower rule counts where both apply.
        "@media (width <= 480px){.S.row" + columns % 1 + "}"
        "@media (480px < width <= 1024px){.S.row" + columns % 2 + "}"
        # One query for screens with the same value.
        "@media (width <= 1024px){.S.row{gap: var(--milton-gap-sm, 0.5rem)}}"
        "@media (width <= 480px){.S.row{display: none !important}}"
    )
    # In the head, with milton's stylesheet.
    assert html.index("<style>") < html.index("</head>")


@pytest.mark.parametrize(
    ("applies_to", "media"),
    [
        ("lower", "(width <= 768px)"),
        ("above", "(width > 480px)"),
        ("only", "(480px < width <= 768px)"),
    ],
)
def test_a_rule_is_for_the_screens_it_names(placeholder, applies_to, media):
    column = add_plugin(
        placeholder, "ColumnPlugin", "en", responsive=[rule("md", {"span": 6}, applies_to)]
    )

    _scope, css = column.get_plugin_class_instance().get_generated_styles(column)

    assert scoped(css) == f"@media {media}{{.S.column{{grid-column-end: span 6}}}}"


def test_the_most_specific_rule_counts(placeholder):
    row = add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        responsive=[
            rule("lg", {"columns": 2}),
            rule("md", {"columns": 3}, "above"),
            rule("md", {"columns": 4}, "only"),
        ],
    )

    _scope, css = row.get_plugin_class_instance().get_generated_styles(row)

    found = re.findall(r"@media ([^{]+)\{[^{]+\{[^}]*repeat\((\d+)", css)
    assert found == [
        # "lg and lower" is all there is up to 480 px.
        ("(width <= 480px)", "2"),
        # "md only" is for fewer screens than any other rule there.
        ("(480px < width <= 768px)", "4"),
        # "up to 1024 px" is more specific than "from 481 px".
        ("(768px < width <= 1024px)", "2"),
        ("(width > 1024px)", "3"),
    ]


def test_and_above_on_the_narrowest_breakpoint_is_every_screen(placeholder):
    flex = add_plugin(
        placeholder, "FlexPlugin", "en", responsive=[rule("sm", {"wrap": True}, "above")]
    )

    _scope, css = flex.get_plugin_class_instance().get_generated_styles(flex)

    assert scoped(css) == ".S.flex{flex-wrap: wrap}"


def test_visibility(placeholder, render_page):
    add_plugin(
        placeholder,
        "DividerPlugin",
        "en",
        responsive=[rule("md", {"visibility": "only"}, "only")],
    )
    add_plugin(
        placeholder,
        "DividerPlugin",
        "en",
        responsive=[rule("lg", {"visibility": "hidden"}, "above")],
    )

    css = scoped(styles(render_page()))

    hidden = "{.S.divider{display: none !important}}"
    # Shown only on md's own screens: hidden on either side of them.
    assert f"@media (width <= 480px){hidden}" in css
    assert f"@media (width > 768px){hidden}" in css
    # Hidden from lg's own screens on.
    assert f"@media (width > 768px){hidden}" in css


def test_child_selectors_and_switched_off_values(placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("md", {"reverse": True})])
    _scope, css = row.get_plugin_class_instance().get_generated_styles(row)
    assert scoped(css) == (
        "@media (width <= 768px){.S.row{direction: rtl}}"
        "@media (width <= 768px){.S.row > *{direction: ltr}}"
    )

    hero = add_plugin(
        placeholder,
        "HeroPlugin",
        "en",
        full_height=True,
        responsive=[rule("md", {"full_height": False})],
    )
    _scope, css = hero.get_plugin_class_instance().get_generated_styles(hero)
    assert scoped(css) == (
        "@media (width <= 768px){.S.hero{min-height: var(--milton-hero-min-height, 0)}}"
    )


def test_plugins_without_rules_get_no_css(placeholder, render_page):
    add_plugin(placeholder, "RowPlugin", "en", columns=2)

    html = render_page()

    assert "rules-" not in html
    assert styles(html) == ""


def test_plugins_with_the_same_rules_share_their_css(placeholder, render_page):
    for _count in range(3):
        add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("md", {"columns": 2})])
    add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("md", {"columns": 3})])

    html = render_page()

    assert len(re.findall(r"<style>", html)) == 2
    assert len(set(re.findall(r"rules-[0-9a-f]{8}", html))) == 2


def test_changed_rules_get_another_scope(placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("md", {"columns": 2})])
    plugin = row.get_plugin_class_instance()
    before, _css = plugin.get_generated_styles(row)

    # CSS a page still has from before the edit no longer matches the row.
    row.responsive = [rule("md", {"columns": 2}), rule("sm", {"columns": 1})]
    after, _css = plugin.get_generated_styles(row)

    assert before != after


def test_unknown_breakpoints_settings_and_values_are_ignored(placeholder, render_page, settings):
    settings.MILTON_BREAKPOINTS = {"phone": 600}
    Breakpoint.objects.exclude(name="phone").delete()
    add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        responsive=[
            rule("tablet", {"columns": 2}),
            rule("phone", {"span": 3, "gap": "</style><script>alert(1)</script>"}),
            rule("phone", {"gap": "lg"}, "sideways"),
            "nonsense",
        ],
    )

    html = render_page()

    assert "<script>alert" not in html
    assert '<div class="row">' in html


def test_rules_in_the_shape_of_milton_0_2_are_read_as_and_lower(placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en", responsive={"md": {"columns": 2}, "sm": {}})

    assert parse_rules(row.responsive) == [rule("md", {"columns": 2})]
    assert row.has_responsive_rule("columns")


def test_row_only_gives_up_stacking_when_a_rule_sets_columns(placeholder, render_page):
    add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("sm", {"gap": "none"})])

    html = render_page()

    assert re.search(r'<div class="row rules-[0-9a-f]{8}">', html)


def test_resolve_splits_the_screens_where_a_rule_begins_or_ends(breakpoints):
    rules = make_rules(
        [rule("lg", {"columns": 2}), rule("sm", {"columns": 1}, "above")],
        breakpoints.values(),
        {"sm": (None, 480), "lg": (769, 1024)},
    )

    assert resolve(rules, ["columns", "gap"]) == [
        (None, 1024, {"columns": 2}),
        (1024, None, {"columns": 1}),
    ]


# The form


def test_row_form_offers_its_layout_fields_and_the_visibility(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "RowPlugin")).content.decode()

    schema = rules_schema(html)
    assert [breakpoint["name"] for breakpoint in schema["breakpoints"]] == ["xl", "lg", "md", "sm"]
    assert schema["breakpoints"][2]["label"] == "md (481 to 768 px)"
    assert schema["appliesTo"] == [["lower", "and lower"], ["above", "and above"], ["only", "only"]]
    settings = {setting["name"]: setting for setting in schema["settings"]}
    # Fields of the row that are not layout stay out of the rules.
    assert list(settings) == ["columns", "gap", "justify", "align", "reverse", "visibility"]
    assert (settings["columns"]["minimum"], settings["columns"]["maximum"]) == (1, 12)
    assert settings["gap"]["choices"][0] == ["none", "None"]
    assert settings["reverse"]["kind"] == "boolean"
    assert settings["visibility"]["choices"] == [
        ["hidden", "Hide on these screens"],
        ["only", "Show only on these screens"],
    ]
    # Collapsed while there are no rules.
    assert not rules_field_is_open(html)


def test_plugin_without_layout_fields_has_the_visibility(admin_client, placeholder):
    html = admin_client.get(add_plugin_url(placeholder, "DividerPlugin")).content.decode()

    assert [setting["name"] for setting in rules_schema(html)["settings"]] == ["visibility"]


def test_forms_have_no_rules_without_breakpoints(admin_client, placeholder, settings):
    settings.MILTON_BREAKPOINTS = {}
    Breakpoint.objects.all().delete()

    html = admin_client.get(add_plugin_url(placeholder, "RowPlugin")).content.decode()

    assert 'name="label"' in html
    assert "responsive_rules" not in html
    assert "Responsive rules" not in html


def test_rules_are_saved_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "RowPlugin")
    rules = [
        rule("sm", {"visibility": "hidden", "columns": "1", "reverse": False}),
        rule("lg", {"columns": 2}, "only"),
        rule("lg", {"gap": "none"}),
    ]

    response = admin_client.post(
        url, {"columns": "4", "tag_type": "div", "responsive_rules": json.dumps(rules)}
    )

    assert response.status_code == 200
    # Widest breakpoint first, "and lower" first; settings in the order of the form.
    assert Row.objects.get().responsive == [
        rule("lg", {"gap": "none"}),
        rule("lg", {"columns": 2}, "only"),
        rule("sm", {"columns": 1, "reverse": False, "visibility": "hidden"}),
    ]


def test_edit_form_shows_stored_rules_and_clears_them(admin_client, placeholder):
    row = add_plugin(
        placeholder, "RowPlugin", "en", columns=3, responsive=[rule("md", {"columns": 2})]
    )
    url = edit_plugin_url(row)

    html = admin_client.get(url).content.decode()

    textarea = re.search(r'<textarea name="responsive_rules"[^>]*>(.*?)</textarea>', html, re.S)
    assert json.loads(textarea.group(1).replace("&quot;", '"')) == [rule("md", {"columns": 2})]
    assert rules_field_is_open(html)

    response = admin_client.post(url, {"columns": "3", "tag_type": "div", "responsive_rules": "[]"})

    assert response.status_code == 200
    row.refresh_from_db()
    assert row.responsive == []


def test_rules_for_breakpoints_that_are_gone_are_dropped_on_saving(admin_client, placeholder):
    row = add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        responsive=[rule("tablet", {"columns": 2}), rule("md", {"columns": 1})],
    )

    html = admin_client.get(edit_plugin_url(row)).content.decode()

    textarea = re.search(r'<textarea name="responsive_rules"[^>]*>(.*?)</textarea>', html, re.S)
    assert "tablet" not in textarea.group(1)


def test_divider_visibility_is_saved_through_the_form(admin_client, placeholder):
    url = add_plugin_url(placeholder, "DividerPlugin")
    rules = [rule("sm", {"visibility": "only"}, "above")]

    admin_client.post(url, {"responsive_rules": json.dumps(rules)})

    assert Divider.objects.get().responsive == rules


@pytest.mark.parametrize(
    ("rules", "message"),
    [
        ([rule("md", {"columns": 13})], "md and lower: Number of columns: enter 12 or less."),
        ([rule("md", {"theme": "dark"})], "md and lower: Unknown setting: theme."),
        ([rule("md", {})], "md and lower: Add at least one setting."),
        ([rule("tv", {"columns": 2})], "Unknown breakpoint: tv."),
        (
            [rule("md", {"gap": "sm"}, "only"), rule("md", {"columns": 2}, "only")],
            "md only: there is another rule for these screens.",
        ),
        ({"md": {"columns": 2}}, "Enter a list of rules."),
    ],
)
def test_the_form_rejects_rules_it_cannot_use(admin_client, placeholder, rules, message):
    url = add_plugin_url(placeholder, "RowPlugin")

    response = admin_client.post(url, {"tag_type": "div", "responsive_rules": json.dumps(rules)})

    assert not Row.objects.exists()
    html = response.content.decode()
    assert message in html.replace("&#x27;", "'")
    # The rules with the error are not left folded away.
    assert rules_field_is_open(html)


def test_rules_are_validated_with_the_plugin_on_the_same_screens(admin_client, placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en")
    url = add_plugin_url(placeholder, "ColumnPlugin", parent=row)
    # Width 4 and offset 2 fit; width 11 from the lg rule and offset 2 do not.
    data = {
        "span": "4",
        "offset": "2",
        "tag_type": "div",
        "responsive_rules": json.dumps([rule("lg", {"span": 11})]),
    }

    response = admin_client.post(url, data)

    assert not Column.objects.exists()
    assert "On screens up to 1024 px: Offset and width together exceed the 12 grid columns." in (
        response.content.decode()
    )

    data["responsive_rules"] = json.dumps([rule("lg", {"span": 11, "offset": 0})])
    admin_client.post(url, data)

    assert Column.objects.get().responsive == [rule("lg", {"span": 11, "offset": 0})]


def test_rules_are_copied_with_the_plugin(placeholder):
    row = add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("md", {"columns": 2})])

    copy_plugins_to_placeholder([row], placeholder, language="en")

    copy = Row.objects.exclude(pk=row.pk).get()
    assert copy.responsive == [rule("md", {"columns": 2})]


# The migration from milton 0.2


def test_the_migration_turns_stored_rules_into_a_list():
    migration = importlib.import_module("milton.migrations.0004_responsive_rule_list")

    assert migration.to_list({"md": {"columns": 2}, "sm": {}}) == [rule("md", {"columns": 2})]
    assert migration.to_list([rule("md", {"columns": 2})]) == [rule("md", {"columns": 2})]
    assert migration.to_list(None) == []
    assert migration.to_dict(
        [rule("md", {"columns": 2, "visibility": "hidden"}), rule("sm", {"gap": "sm"}, "only")]
    ) == {"md": {"columns": 2, "visibility": "hidden"}}
    assert migration.to_dict(
        [rule("md", {"speed": 200, "visibility": "hidden"})], {"visibility"}
    ) == {"md": {"visibility": "hidden"}}


# The SCSS module for the project


def test_scss_module_has_the_sites_breakpoints(settings):
    settings.MILTON_BREAKPOINTS = {"md": 768, "sm": 480}
    settings.MILTON_GRID_COLUMNS = 8

    scss = build_scss()

    assert '$breakpoints: (\n  "sm": 480px,\n  "md": 768px,\n);' in scss
    assert '$narrower: (\n  "sm": null,\n  "md": 480px,\n);' in scss
    assert "$grid-columns: 8;" in scss
    assert '"md": var(--milton-gap-md, 1rem),' in scss
    assert "@mixin screens($name, $applies-to: lower)" in scss


def test_scss_command_writes_and_checks_the_file(tmp_path, settings, capsys):
    path = tmp_path / "styles" / "_milton.scss"

    call_command("milton_scss", str(path))
    assert path.read_text(encoding="utf-8") == build_scss()
    call_command("milton_scss", str(path), "--check")

    settings.MILTON_BREAKPOINTS = {"sm": 500}
    with pytest.raises(CommandError, match="out of date"):
        call_command("milton_scss", str(path), "--check")
    with pytest.raises(CommandError, match="needs the path"):
        call_command("milton_scss", "--check")

    capsys.readouterr()
    call_command("milton_scss")
    assert '"sm": 500px' in capsys.readouterr().out


def test_show_only_rules_count_together(placeholder):
    divider = add_plugin(
        placeholder,
        "DividerPlugin",
        "en",
        responsive=[
            rule("sm", {"visibility": "only"}),
            rule("lg", {"visibility": "only"}, "only"),
        ],
    )

    _scope, css = divider.get_plugin_class_instance().get_generated_styles(divider)

    # Shown up to 480 px and from 769 to 1024 px, hidden between and above.
    hidden = "{.S.divider{display: none !important}}"
    assert scoped(css) == f"@media (480px < width <= 768px){hidden}@media (width > 1024px){hidden}"
