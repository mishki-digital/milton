"""Size sets that editors add in the admin, on top of MILTON_SIZE_SETS."""

import re

import pytest
from cms.api import add_plugin
from django.core.exceptions import ValidationError
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from milton.breakpoints import describe_band, get_bands
from milton.checks import check_settings
from milton.cms_plugins.slider import SliderForm
from milton.images import (
    Size,
    describe_dimensions,
    format_aspect_ratio,
    get_size_set,
    get_size_set_choices,
    get_size_sets,
)
from milton.models import Breakpoint, ImageSize, ImageSizeSet, ResponsiveImage

from .test_admin import add_plugin_url

SITE_CHOICES = [("teaser", "Teaser"), ("square", "Square"), ("banner", "Banner")]


@pytest.fixture
def portrait(breakpoints):
    size_set = ImageSizeSet.objects.create(
        label="Portrait", name="portrait", width=600, aspect_ratio="3:4"
    )
    ImageSize.objects.create(size_set=size_set, breakpoint=breakpoints["sm"], width=300)
    return size_set


def test_size_sets_from_the_admin_follow_those_of_the_site(portrait):
    assert get_size_set_choices() == [*SITE_CHOICES, ("portrait", "Portrait")]
    size_set = get_size_set("portrait")
    assert (size_set.name, size_set.label) == ("portrait", "Portrait")
    assert (size_set.width, size_set.height, size_set.aspect_ratio) == (600, None, 0.75)
    assert [(size.max_width, size.width) for size in size_set.sizes] == [(480, 300)]


def test_the_sites_size_sets_need_no_query(django_assert_num_queries, db):
    with django_assert_num_queries(0):
        assert get_size_set("teaser").width == 800
        assert get_size_set("") is None


def test_a_name_in_the_settings_wins(db):
    row = ImageSizeSet(label="Other teaser", name="teaser", width=10)
    with pytest.raises(ValidationError) as error:
        row.full_clean()
    assert "name" in error.value.message_dict
    # A row that got in anyway, say before the setting had the name, is ignored.
    row.save()
    assert get_size_set("teaser").width == 800
    assert get_size_sets()["teaser"].label == "Teaser"
    assert get_size_set_choices() == SITE_CHOICES


@pytest.mark.parametrize(
    ("values", "field"),
    [
        ({}, "__all__"),
        ({"aspect_ratio": "wide"}, "aspect_ratio"),
        ({"width": 0}, "width"),
    ],
)
def test_a_size_set_needs_readable_dimensions(db, values, field):
    with pytest.raises(ValidationError) as error:
        ImageSizeSet(label="New", name="new", **values).full_clean()
    assert field in error.value.message_dict


def test_a_responsive_image_renders_with_a_size_set_from_the_admin(
    portrait, placeholder, render_page, make_image
):
    add_plugin(
        placeholder,
        "ResponsiveImagePlugin",
        "en",
        image=make_image(1600, 1200),
        size_set="portrait",
    )
    html = render_page()
    assert 'width="600" height="800"' in html
    assert "(max-width: 480px) 300px" in html


def test_a_deleted_size_set_leaves_the_image_as_uploaded(
    portrait, placeholder, render_page, make_image
):
    add_plugin(
        placeholder,
        "ResponsiveImagePlugin",
        "en",
        image=make_image(1600, 1200),
        size_set="portrait",
    )
    portrait.delete()
    assert 'width="1600" height="1200"' in render_page()


def test_form_classes_are_built_without_the_database():
    # No ``db`` fixture: a query here would fail the test. Form classes are
    # built while Django starts, before the tables may exist.
    assert "size_set" in SliderForm.base_fields
    ResponsiveImage._meta.get_field("size_set").formfield()


def test_plugin_form_offers_both_kinds_of_size_sets(admin_client, placeholder, portrait):
    html = admin_client.get(add_plugin_url(placeholder, "ResponsiveImagePlugin")).content.decode()
    assert '<select name="size_set"' in html
    assert '<option value="teaser">Teaser</option>' in html
    assert '<option value="portrait">Portrait</option>' in html


def test_plugin_form_looks_size_sets_up_once(admin_client, placeholder, portrait):
    with CaptureQueriesContext(connection) as queries:
        admin_client.get(add_plugin_url(placeholder, "ResponsiveImagePlugin"))
    lookups = [query for query in queries if '"milton_imagesizeset"' in query["sql"]]
    assert len(lookups) == 1


def test_plugin_form_refuses_an_unknown_size_set(db, portrait):
    field = ResponsiveImage._meta.get_field("size_set").formfield()
    assert field.clean("portrait") == "portrait"
    assert field.clean("") == ""
    with pytest.raises(ValidationError):
        field.clean("gone")


def test_plugin_form_keeps_the_value_while_there_are_no_size_sets(db, settings):
    settings.MILTON_SIZE_SETS = {}
    field = ResponsiveImage._meta.get_field("size_set").formfield()
    assert field.widget.is_hidden
    assert field.clean("gone") == "gone"


def test_admin_lists_the_sites_size_sets_and_the_added_ones(
    admin_client, portrait, placeholder, make_image
):
    add_plugin(placeholder, "ResponsiveImagePlugin", "en", image=make_image(), size_set="portrait")
    html = admin_client.get(reverse("admin:milton_imagesizeset_changelist")).content.decode()
    assert "<strong>Teaser</strong> (800 px wide, 2:1)" in html
    assert "600 px wide, 3:4" in html
    assert "1 plugin" in html


def test_admin_adds_a_size_set_with_sizes(admin_client, breakpoints):
    response = admin_client.post(
        reverse("admin:milton_imagesizeset_add"),
        {
            "label": "Wide banner",
            "name": "wide-banner",
            "width": "1400",
            "height": "",
            "aspect_ratio": "21:9",
            "sizes-TOTAL_FORMS": "1",
            "sizes-INITIAL_FORMS": "0",
            "sizes-MIN_NUM_FORMS": "0",
            "sizes-MAX_NUM_FORMS": "1000",
            "sizes-0-breakpoint": str(breakpoints["md"].pk),
            "sizes-0-applies_to": "lower",
            "sizes-0-width": "768",
            "sizes-0-height": "",
            "sizes-0-aspect_ratio": "4:3",
        },
    )
    assert response.status_code == 302, response.context["adminform"].form.errors
    size_set = get_size_set("wide-banner")
    assert size_set.aspect_ratio == pytest.approx(21 / 9)
    assert size_set.sizes[0].aspect_ratio == pytest.approx(4 / 3)


def test_admin_offers_the_breakpoints_for_a_size(admin_client, breakpoints):
    html = admin_client.get(reverse("admin:milton_imagesizeset_add")).content.decode()
    assert f'<option value="{breakpoints["md"].pk}">md (481 to 768 px)</option>' in html
    assert f'<option value="{breakpoints["sm"].pk}">sm (up to 480 px)</option>' in html


def test_admin_does_not_let_the_name_change(admin_client, portrait):
    url = reverse("admin:milton_imagesizeset_change", args=[portrait.pk])
    html = admin_client.get(url).content.decode()
    assert 'name="label"' in html
    assert 'name="name"' not in html


def test_admin_refuses_a_name_of_the_site(admin_client, db):
    response = admin_client.post(
        reverse("admin:milton_imagesizeset_add"),
        {
            "label": "Teaser",
            "name": "teaser",
            "width": "500",
            "sizes-TOTAL_FORMS": "0",
            "sizes-INITIAL_FORMS": "0",
        },
    )
    assert response.status_code == 200
    assert "name" in response.context["adminform"].form.errors
    assert not ImageSizeSet.objects.exists()


@pytest.mark.parametrize(
    ("ratio", "text"),
    [(1.5, "3:2"), (2, "2:1"), (16 / 9, "16:9"), (0.75, "3:4"), (1, "1:1"), (1.2345, "1.23:1")],
)
def test_format_aspect_ratio(ratio, text):
    assert format_aspect_ratio(ratio) == text


def test_describe_dimensions():
    assert describe_dimensions(800, None, 1.5) == "800 px wide, 3:2"
    assert describe_dimensions(None, 300, None) == "300 px high"
    assert describe_dimensions() == ""


# Sizes for a breakpoint "and lower", "and above" or "only"


def add_size(size_set, breakpoint, applies_to, **dimensions):
    return ImageSize.objects.create(
        size_set=size_set, breakpoint=breakpoint, applies_to=applies_to, **dimensions
    )


def test_a_breakpoint_stands_for_the_screens_above_the_next_narrower_one(breakpoints):
    assert get_bands() == {
        "sm": (None, 480),
        "md": (481, 768),
        "lg": (769, 1024),
        "xl": (1025, 1440),
    }

    # An editors' breakpoint takes its screens from the next wider one.
    Breakpoint.objects.create(name="tablet", max_width=900)
    bands = get_bands()
    assert (bands["tablet"], bands["lg"]) == ((769, 900), (901, 1024))
    assert describe_band("lg", bands["lg"]) == "lg (901 to 1024 px)"
    assert describe_band("sm", bands["sm"]) == "sm (up to 480 px)"


def test_and_lower_is_the_default(portrait):
    size = portrait.sizes.get()
    assert size.applies_to == "lower"
    assert str(size) == "sm and lower"


@pytest.mark.parametrize(
    ("applies_to", "screens", "media", "text"),
    [
        ("lower", (None, 768), "(max-width: 768px)", "md and lower"),
        ("above", (481, None), "(min-width: 481px)", "md and above"),
        ("only", (481, 768), "(min-width: 481px) and (max-width: 768px)", "md only"),
    ],
)
def test_the_screens_of_a_size(breakpoints, applies_to, screens, media, text):
    size_set = ImageSizeSet.objects.create(label="Wide", name="wide", width=1000)
    row = add_size(size_set, breakpoints["md"], applies_to, width=500)

    size = get_size_set("wide").sizes[0]

    assert (size.min_width, size.max_width) == screens
    assert size.media == media
    assert str(row) == text


def test_the_narrowest_breakpoint_has_no_lower_end(breakpoints):
    size_set = ImageSizeSet.objects.create(label="Wide", name="wide", width=1000)
    add_size(size_set, breakpoints["sm"], "only", width=300)
    add_size(size_set, breakpoints["sm"], "above", width=600)

    only, above = sorted(get_size_set("wide").sizes, key=lambda size: size.precedence)

    assert only.media == "(max-width: 480px)"
    # Every screen: the same as the size set's own size.
    assert above.media == "(min-width: 0px)"


def test_and_lower_sizes_need_no_further_query(portrait, django_assert_num_queries):
    with django_assert_num_queries(3):
        get_size_set("portrait")

    add_size(portrait, Breakpoint.objects.get(name="lg"), "only", width=500)
    # One more, for where the breakpoint's own screens begin.
    with django_assert_num_queries(4):
        get_size_set("portrait")


def test_the_most_specific_size_is_tried_first():
    sizes = [
        Size(min_width=481),
        Size(max_width=1024),
        Size(min_width=1025),
        Size(max_width=480),
        Size(min_width=481, max_width=768),
        Size(min_width=1025, max_width=1440),
    ]

    ordered = sorted(sizes, key=lambda size: size.precedence)

    assert [size.media for size in ordered] == [
        # "only", then "and lower" from the narrowest, then "and above" from the widest
        "(min-width: 481px) and (max-width: 768px)",
        "(min-width: 1025px) and (max-width: 1440px)",
        "(max-width: 480px)",
        "(max-width: 1024px)",
        "(min-width: 1025px)",
        "(min-width: 481px)",
    ]


def test_a_picture_gets_a_source_for_each_crop(placeholder, render_page, make_image, breakpoints):
    size_set = ImageSizeSet.objects.create(
        label="Stage", name="stage", width=800, aspect_ratio="2:1"
    )
    add_size(size_set, breakpoints["xl"], "above", width=1200, aspect_ratio="3:1")
    add_size(size_set, breakpoints["sm"], "lower", width=400, aspect_ratio="1:1")
    add_size(size_set, breakpoints["md"], "only", width=600, aspect_ratio="4:3")
    add_plugin(
        placeholder, "ResponsiveImagePlugin", "en", image=make_image(2400, 1800), size_set="stage"
    )

    html = render_page()

    media = re.findall(r'<source media="([^"]+)"[^>]*width="(\d+)" height="(\d+)"', html)
    assert media == [
        ("(min-width: 481px) and (max-width: 768px)", "600", "450"),
        ("(max-width: 480px)", "400", "400"),
        ("(min-width: 1025px)", "1200", "400"),
    ]
    assert re.search(r'<img class="image[^>]*width="800" height="400"', html)


def test_sizes_of_the_same_shape_share_one_srcset(
    placeholder, render_page, make_image, breakpoints
):
    size_set = ImageSizeSet.objects.create(label="Wide", name="wide", width=600)
    add_size(size_set, breakpoints["lg"], "above", width=1000)
    add_size(size_set, breakpoints["sm"], "lower", width=300)
    add_plugin(
        placeholder, "ResponsiveImagePlugin", "en", image=make_image(2400, 1800), size_set="wide"
    )

    html = render_page()

    assert "<source" not in html
    assert (
        'sizes="(max-width: 300px) 100vw, (max-width: 480px) 300px, '
        "(min-width: 769px) and (max-width: 1000px) 100vw, (min-width: 769px) 1000px, "
        '(max-width: 600px) 100vw, 600px"'
    ) in html
    assert " 1000w" in html


def test_sizes_in_the_settings_can_say_from_which_width(settings, db):
    settings.MILTON_SIZE_SETS = {
        "wide": {
            "width": 600,
            "sizes": [{"min_width": 1025, "width": 1000}, {"max_width": 480, "width": 300}],
        }
    }
    assert check_settings(None) == []
    assert [size.media for size in get_size_set("wide").sizes] == [
        "(min-width: 1025px)",
        "(max-width: 480px)",
    ]

    settings.MILTON_SIZE_SETS = {"wide": {"sizes": [{"width": 300}]}}
    (error,) = check_settings(None)
    assert error.id == "milton.E005"
    assert "'max_width', a 'min_width' or both" in error.msg


def test_admin_form_asks_for_a_breakpoint_and_what_it_applies_to(admin_client, portrait):
    url = reverse("admin:milton_imagesizeset_change", args=[portrait.pk])
    html = admin_client.get(url).text

    assert "Sizes for breakpoints" in html
    assert "Sizes for smaller screens" not in html
    headers = re.findall(r'<th class="column-(\w+)[^"]*">\s*([^<\n]+)', html)
    assert headers[:2] == [("breakpoint", "Breakpoint"), ("applies_to", "Applies to")]
    select = html[html.index('name="sizes-0-applies_to"') :]
    assert re.findall(r"<option[^>]*>([^<]+)</option>", select[: select.index("</select>")]) == [
        "and lower",
        "and above",
        "only",
    ]
    assert '<option value="lower" selected>and lower</option>' in select
    # The line is named as it reads.
    assert "sm and lower" in html
    # A new line starts with "and lower" as well.
    empty = html[html.index('name="sizes-__prefix__-applies_to"') :]
    assert '<option value="lower" selected>and lower</option>' in empty[: empty.index("</select>")]


def test_admin_takes_a_breakpoint_once_for_each_choice(admin_client, portrait, breakpoints):
    url = reverse("admin:milton_imagesizeset_change", args=[portrait.pk])
    size = portrait.sizes.get()
    data = {
        "label": "Portrait",
        "width": "600",
        "aspect_ratio": "3:4",
        "sizes-TOTAL_FORMS": "2",
        "sizes-INITIAL_FORMS": "1",
        "sizes-0-id": str(size.pk),
        "sizes-0-size_set": str(portrait.pk),
        "sizes-0-breakpoint": str(breakpoints["sm"].pk),
        "sizes-0-applies_to": "lower",
        "sizes-0-width": "300",
        "sizes-1-size_set": str(portrait.pk),
        "sizes-1-breakpoint": str(breakpoints["sm"].pk),
        "sizes-1-applies_to": "lower",
        "sizes-1-width": "200",
    }

    response = admin_client.post(url, data)
    assert response.status_code == 200
    assert portrait.sizes.count() == 1

    response = admin_client.post(url, {**data, "sizes-1-applies_to": "above"})
    assert response.status_code == 302
    assert sorted(str(size) for size in portrait.sizes.all()) == ["sm and above", "sm and lower"]
