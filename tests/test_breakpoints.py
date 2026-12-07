"""Breakpoints: the site's own are synced from the settings, editors add more."""

import json
import re
from pathlib import Path

import pytest
from cms.api import add_plugin
from cms.plugin_pool import plugin_pool
from django.contrib.staticfiles import finders
from django.core.exceptions import ValidationError
from django.core.signals import request_started
from django.urls import reverse

from milton.apps import MiltonConfig
from milton.breakpoints import (
    get_breakpoints,
    get_site_breakpoints,
    sync_after_migrate,
    sync_breakpoints,
    sync_on_first_request,
)
from milton.models import Breakpoint, ImageSize, ImageSizeSet

from .test_admin import add_plugin_url, rules_schema
from .test_responsive import edit_plugin_url

SITE = [("sm", 480, True), ("md", 768, True), ("lg", 1024, True), ("xl", 1440, True)]


def rows():
    return [(row.name, row.max_width, row.from_settings) for row in Breakpoint.objects.all()]


@pytest.fixture
def tablet(db):
    return Breakpoint.objects.create(name="tablet", max_width=900)


@pytest.fixture
def slider(placeholder):
    return add_plugin(placeholder, "SliderPlugin", "en")


def make_rule(slider, breakpoint):
    slider.responsive = [
        {"breakpoint": breakpoint.name, "applies_to": "lower", "settings": {"slides_per_view": "2"}}
    ]
    slider.save()


def test_the_sites_breakpoints_are_rows_after_migrate(db):
    assert rows() == SITE


def test_site_breakpoints_come_from_the_settings_without_a_query(django_assert_num_queries, db):
    with django_assert_num_queries(0):
        breakpoints = get_site_breakpoints()
    assert [(b.name, b.max_width, b.pk) for b in breakpoints] == [
        (name, width, None) for name, width, _site in SITE
    ]


def test_all_breakpoints_are_sorted_by_width(tablet):
    assert [b.name for b in get_breakpoints()] == ["sm", "md", "tablet", "lg", "xl"]


def test_reading_breakpoints_that_are_in_sync_writes_nothing(django_assert_num_queries, tablet):
    with django_assert_num_queries(1):
        get_breakpoints()


def test_a_new_setting_becomes_a_row(settings, tablet):
    settings.MILTON_BREAKPOINTS = {"sm": 480, "md": 768, "lg": 1024, "xl": 1440, "xxl": 1920}

    assert [b.name for b in get_breakpoints()] == ["sm", "md", "tablet", "lg", "xl", "xxl"]
    assert Breakpoint.objects.get(name="xxl").from_settings


def test_a_changed_width_is_written_to_the_same_row(settings, slider, breakpoints):
    md = breakpoints["md"]
    make_rule(slider, md)
    size_set = ImageSizeSet.objects.create(label="Portrait", name="portrait", width=600)
    size = ImageSize.objects.create(size_set=size_set, breakpoint=md, width=300)

    settings.MILTON_BREAKPOINTS = {"sm": 480, "md": 800, "lg": 1024, "xl": 1440}
    assert sync_breakpoints() is True

    # Nothing was deleted and made again: what pointed at the row still does.
    assert Breakpoint.objects.get(name="md").pk == md.pk
    size.refresh_from_db()
    assert (size.breakpoint_id, size.breakpoint.max_width) == (md.pk, 800)
    assert size_set.as_size_set().sizes[0].max_width == 800
    assert list(slider.get_options()["breakpoints"]) == ["801"]


def test_syncing_again_changes_nothing(settings, tablet):
    settings.MILTON_BREAKPOINTS = {"sm": 500, "wide": 1600}
    assert sync_breakpoints() is True
    before = list(Breakpoint.objects.values_list("pk", "name", "max_width", "from_settings"))

    assert sync_breakpoints() is False
    assert list(Breakpoint.objects.values_list("pk", "name", "max_width", "from_settings")) == (
        before
    )


def test_a_breakpoint_taken_out_of_the_settings_stays_and_becomes_the_editors(settings, slider):
    md = Breakpoint.objects.get(name="md")
    make_rule(slider, md)

    settings.MILTON_BREAKPOINTS = {"sm": 480}
    sync_breakpoints()

    assert rows() == [
        ("sm", 480, True),
        ("md", 768, False),
        ("lg", 1024, False),
        ("xl", 1440, False),
    ]
    # Rules name their breakpoint, which is still there.
    assert [rule.breakpoint.pk for rule in slider.get_responsive_rules()] == [md.pk]


def test_the_sync_leaves_the_editors_breakpoints_alone(settings, tablet):
    settings.MILTON_BREAKPOINTS = {"sm": 500, "wide": 1600}
    sync_breakpoints()

    tablet.refresh_from_db()
    assert (tablet.name, tablet.max_width, tablet.from_settings) == ("tablet", 900, False)


def test_a_setting_adopts_the_editors_breakpoint_of_the_same_name(settings, tablet, slider):
    make_rule(slider, tablet)

    settings.MILTON_BREAKPOINTS = {"sm": 480, "tablet": 960}
    sync_breakpoints()

    adopted = Breakpoint.objects.get(name="tablet")
    assert (adopted.pk, adopted.max_width, adopted.from_settings) == (tablet.pk, 960, True)
    assert [rule.upto for rule in slider.get_responsive_rules()] == [960]


def test_malformed_settings_are_left_out(settings, db):
    settings.MILTON_BREAKPOINTS = {"Tablet-wide": 768, "sm": "480", "md": True, "lg": 1024}
    assert [(b.name, b.max_width) for b in get_site_breakpoints()] == [("lg", 1024)]

    settings.MILTON_BREAKPOINTS = (480, 768)
    assert get_site_breakpoints() == []


def test_sync_after_migrate_runs_for_the_database_of_the_model(settings, db):
    settings.MILTON_BREAKPOINTS = {"sm": 480, "huge": 2400}

    sync_after_migrate(sender=None, using="other")
    assert not Breakpoint.objects.filter(name="huge").exists()

    sync_after_migrate(sender=None, using="default")
    assert Breakpoint.objects.get(name="huge").from_settings


def test_the_first_request_of_a_process_syncs(settings, client, db):
    settings.MILTON_BREAKPOINTS = {"sm": 480, "huge": 2400}
    # As after a restart: the app connects the receiver when Django starts.
    request_started.connect(sync_on_first_request, dispatch_uid="milton.sync_breakpoints")

    client.get("/en/admin/login/")
    assert Breakpoint.objects.get(name="huge").from_settings

    # Once is enough: later requests do not sync again.
    Breakpoint.objects.filter(name="huge").delete()
    client.get("/en/admin/login/")
    assert not Breakpoint.objects.filter(name="huge").exists()


def test_a_failing_sync_does_not_fail_the_request(caplog):
    # This test may not use the database, as a project's own tests may not.
    request_started.connect(sync_on_first_request, dispatch_uid="milton.sync_breakpoints")

    sync_on_first_request(sender=None)

    assert "Could not sync milton's breakpoints" in caplog.text
    assert not request_started.disconnect(dispatch_uid="milton.sync_breakpoints")


def test_the_app_connects_the_sync(db):
    from django.apps import apps
    from django.db.models.signals import post_migrate

    config = apps.get_app_config("milton")
    assert isinstance(config, MiltonConfig)
    assert post_migrate.disconnect(sync_after_migrate, sender=config) is True
    post_migrate.connect(sync_after_migrate, sender=config)


# Validation


def test_names_are_lowercase_letters_and_digits(db):
    for name in ("Tablet", "tablet-wide", "9inch", "tablet wide", ""):
        with pytest.raises(ValidationError) as error:
            Breakpoint(name=name, max_width=900).full_clean()
        assert "name" in error.value.message_dict

    Breakpoint(name="tablet2", max_width=900).full_clean()


def test_two_breakpoints_cannot_have_the_same_width(db):
    with pytest.raises(ValidationError) as error:
        Breakpoint(name="tablet", max_width=768).full_clean()
    assert error.value.message_dict["max_width"] == ["The breakpoint md has this width already."]


# Rules of plugins


def rule(name, settings, applies_to="lower"):
    return {"breakpoint": name, "applies_to": applies_to, "settings": settings}


def test_and_lower_rules_for_the_sites_breakpoints_need_no_query(
    placeholder, django_assert_num_queries
):
    row = add_plugin(
        placeholder, "RowPlugin", "en", responsive=[rule("md", {"columns": 2}), rule("sm", {})]
    )

    with django_assert_num_queries(0):
        rules = row.get_responsive_rules()
    assert [(r.breakpoint.name, r.settings, r.after, r.upto) for r in rules] == [
        ("md", {"columns": 2}, None, 768)
    ]


def test_other_rules_read_all_breakpoints_once(placeholder, tablet, django_assert_num_queries):
    row = add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        responsive=[rule("tablet", {"columns": 2}), rule("lg", {"gap": "sm"}, "only")],
    )
    plugin = row.get_plugin_class_instance()

    with django_assert_num_queries(1):
        classes = plugin.get_css_classes(row)
        scope, _css = plugin.get_generated_styles(row)

    assert "row-keep-columns" in classes
    assert scope
    # lg's own screens begin above the editors' breakpoint.
    assert [(r.after, r.upto) for r in row.get_responsive_rules()] == [(None, 900), (900, 1024)]


def test_plugin_forms_offer_the_editors_breakpoints(admin_client, placeholder, tablet):
    url = add_plugin_url(placeholder, "RowPlugin")
    html = admin_client.get(url).text

    assert [breakpoint["label"] for breakpoint in rules_schema(html)["breakpoints"]] == [
        "xl (1025 to 1440 px)",
        "lg (901 to 1024 px)",
        "tablet (769 to 900 px)",
        "md (481 to 768 px)",
        "sm (up to 480 px)",
    ]

    data = {"tag_type": "div", "responsive_rules": json.dumps([rule("tablet", {"columns": 2})])}
    response = admin_client.post(url, data)
    assert response.status_code == 200
    row = placeholder.get_plugins().get().get_bound_plugin()
    assert row.responsive == [rule("tablet", {"columns": 2})]


def test_size_forms_offer_the_editors_breakpoints(admin_client, tablet):
    # By name, with its own screens: those wider than the next narrower breakpoint.
    size_form = admin_client.get(reverse("admin:milton_imagesizeset_add")).text
    assert f'<option value="{tablet.pk}">tablet (769 to 900 px)</option>' in size_form
    # The next wider breakpoint begins where the editors' one ends.
    assert "lg (901 to 1024 px)</option>" in size_form


def test_rules_for_a_deleted_breakpoint_are_ignored(tablet, slider):
    make_rule(slider, tablet)

    tablet.delete()

    slider.refresh_from_db()
    assert slider.get_responsive_rules() == []
    assert "breakpoints" not in slider.get_options()


def styles(html):
    """The generated style blocks of a page."""
    return re.findall(r"<style>(.+?)</style>", html)


def test_rules_on_the_editors_breakpoints_fit_in_with_the_sites(placeholder, render_page, tablet):
    Breakpoint.objects.create(name="phone", max_width=600)
    add_plugin(
        placeholder,
        "RowPlugin",
        "en",
        columns=4,
        responsive=[
            rule("lg", {"columns": 3}),
            rule("tablet", {"columns": 2, "gap": "sm"}),
            rule("phone", {"gap": "none"}),
            rule("sm", {"columns": 1}),
        ],
    )

    css = "".join(styles(render_page()))

    # Each value holds up to where a more specific rule takes over.
    for media, columns in (
        ("(width <= 480px)", 1),
        ("(480px < width <= 900px)", 2),
        ("(900px < width <= 1024px)", 3),
    ):
        assert f"@media {media}{{" in css
        assert re.search(
            re.escape(f"@media {media}{{")
            + r"\S+\{grid-auto-flow: row; "
            + re.escape(f"grid-template-columns: repeat({columns}"),
            css,
        )
    assert re.search(r"@media \(600px < width <= 900px\)\{\S+\{gap: var\(--milton-gap-sm", css)
    assert re.search(r"@media \(width <= 600px\)\{\S+\{gap: 0\}", css)


def test_the_css_follows_an_edit_of_the_plugin(admin_client, placeholder, tablet):
    row = add_plugin(placeholder, "RowPlugin", "en", responsive=[rule("tablet", {"columns": 2})])

    response = admin_client.post(
        edit_plugin_url(row),
        {"tag_type": "div", "responsive_rules": json.dumps([rule("tablet", {"columns": 3})])},
    )

    # django CMS hands the styles of the plugin to the page it is edited on.
    assert response.status_code == 200
    assert "repeat(3, minmax(0, 1fr))" in response.text


def squeeze(css):
    """CSS as the build writes it: no spaces, no zero before a decimal point."""
    return re.sub(r"(?<![0-9])0\.", ".", re.sub(r"\s+", "", css))


def modifier(name, value):
    """The name of milton's own class for a value, as get_modifiers() makes it."""
    if name in ("direction", "placement"):
        return value
    slug = name.replace("_", "-")
    if isinstance(value, bool):
        return slug if value else f"no-{slug}"
    return f"{slug}-{value}"


def rule_values(setting):
    if setting.kind == "choice":
        return [value for value, _label in setting.choices]
    if setting.kind == "boolean":
        return [True]
    return range(max(setting.minimum, 1), setting.maximum + 1)


@pytest.mark.parametrize(
    "plugin_name",
    [
        "RowPlugin",
        "ColumnPlugin",
        "FlexPlugin",
        "HeroPlugin",
        "ResponsiveImageOverlayPlugin",
    ],
)
def test_rule_css_is_what_miltons_own_classes_do(plugin_name):
    stylesheet = squeeze(Path(finders.find("milton/milton.css")).read_text(encoding="utf-8"))
    plugin = plugin_pool.get_plugin(plugin_name)()
    checked = 0

    for setting in plugin.get_rule_settings():
        if setting.name not in plugin.responsive_fields:
            continue
        for value in rule_values(setting):
            styles = plugin.get_rule_styles(setting.name, value)
            assert styles, (setting.name, value)
            if value == "row":
                continue  # the direction a flex layout has without a class
            for suffix, declarations in styles.items():
                block = f"{plugin.block_class}-{modifier(setting.name, value)}"
                css = f".{block}{suffix}{{{declarations}}}"
                assert squeeze(css) in stylesheet, css
                checked += 1

    assert checked


# Admin


def test_admin_lists_all_breakpoints_and_who_they_belong_to(admin_client, placeholder, tablet):
    add_plugin(placeholder, "RowPlugin", "en", responsive={"tablet": {"columns": 2}})
    slider = add_plugin(placeholder, "SliderPlugin", "en")
    make_rule(slider, tablet)

    html = admin_client.get(reverse("admin:milton_breakpoint_changelist")).text

    assert "cannot be changed or deleted here" in html
    names = [html.index(f">{name}<") for name in ("sm", "md", "tablet", "lg", "xl")]
    assert names == sorted(names)
    assert html.count("The site</td>") == 4
    assert html.count("Editors</td>") == 1
    assert "900 px" in html
    assert "2 plugins" in html


def test_admin_list_shows_the_settings_as_they_are_now(admin_client, settings, db):
    settings.MILTON_BREAKPOINTS = {"sm": 480, "huge": 2400}

    html = admin_client.get(reverse("admin:milton_breakpoint_changelist")).text

    assert ">huge<" in html
    assert "2400 px" in html


def test_admin_cannot_change_or_delete_a_breakpoint_of_the_site(admin_client, breakpoints):
    md = breakpoints["md"]
    change_url = reverse("admin:milton_breakpoint_change", args=[md.pk])

    html = admin_client.get(change_url).text
    assert 'name="max_width"' not in html
    assert 'name="_save"' not in html
    assert "/delete/" not in html

    assert admin_client.post(change_url, {"name": "md", "max_width": "700"}).status_code == 403
    delete_url = reverse("admin:milton_breakpoint_delete", args=[md.pk])
    assert admin_client.post(delete_url, {"post": "yes"}).status_code == 403
    md.refresh_from_db()
    assert (md.max_width, md.from_settings) == (768, True)


def test_admin_does_not_delete_a_breakpoint_of_the_site_with_others(admin_client, tablet):
    md = Breakpoint.objects.get(name="md")
    response = admin_client.post(
        reverse("admin:milton_breakpoint_changelist"),
        {"action": "delete_selected", "_selected_action": [md.pk, tablet.pk], "post": "yes"},
    )

    assert response.status_code == 403
    assert Breakpoint.objects.filter(pk__in=[md.pk, tablet.pk]).count() == 2


def test_admin_adds_changes_and_deletes_an_editors_breakpoint(admin_client, db):
    response = admin_client.post(
        reverse("admin:milton_breakpoint_add"), {"name": "tablet", "max_width": "900"}
    )
    assert response.status_code == 302, response.context["adminform"].form.errors
    tablet = Breakpoint.objects.get(name="tablet")
    assert (tablet.max_width, tablet.from_settings) == (900, False)

    change_url = reverse("admin:milton_breakpoint_change", args=[tablet.pk])
    html = admin_client.get(change_url).text
    assert 'name="max_width"' in html
    # Plugins keep their rules under the name.
    assert 'name="name"' not in html
    assert admin_client.post(change_url, {"max_width": "920"}).status_code == 302
    tablet.refresh_from_db()
    assert (tablet.name, tablet.max_width) == ("tablet", 920)

    delete_url = reverse("admin:milton_breakpoint_delete", args=[tablet.pk])
    assert admin_client.post(delete_url, {"post": "yes"}).status_code == 302
    assert not Breakpoint.objects.filter(name="tablet").exists()


def test_admin_refuses_a_bad_name_a_taken_name_and_a_taken_width(admin_client, db):
    url = reverse("admin:milton_breakpoint_add")

    for data, field in (
        ({"name": "Tablet wide", "max_width": "900"}, "name"),
        ({"name": "md", "max_width": "900"}, "name"),
        ({"name": "tablet", "max_width": "768"}, "max_width"),
    ):
        response = admin_client.post(url, data)
        assert response.status_code == 200
        assert list(response.context["adminform"].form.errors) == [field]
    assert Breakpoint.objects.count() == 4
