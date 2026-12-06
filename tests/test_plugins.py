import pytest
from cms.api import add_plugin
from cms.plugin_pool import plugin_pool
from django.core.exceptions import ValidationError

from milton.models import Column, Row


def test_plugins_are_registered():
    # get_all_plugins() leaves out plugins that need a parent on django CMS 5.0.
    registered = set(plugin_pool.plugins)
    assert {
        "MiltonSectionPlugin",
        "MiltonRowPlugin",
        "MiltonColumnPlugin",
        "MiltonFlexPlugin",
        "MiltonPicturePlugin",
        "MiltonCollapsiblePlugin",
        "MiltonCollapsibleTriggerPlugin",
        "MiltonDividerPlugin",
        "MiltonCardPlugin",
        "MiltonHeroPlugin",
        "MiltonPictureOverlayPlugin",
        "MiltonSliderPlugin",
        "MiltonSlidePlugin",
    } <= registered


def test_section_row_column_render_nested(placeholder, render_page):
    section = add_plugin(placeholder, "MiltonSectionPlugin", "en", theme="dark", padding="top")
    row = add_plugin(
        placeholder,
        "MiltonRowPlugin",
        "en",
        target=section,
        columns=3,
        gap="md",
        align="center",
        reverse=True,
        attributes={"class": "custom", "data-test": "row"},
    )
    add_plugin(
        placeholder, "MiltonColumnPlugin", "en", target=row, span=2, offset=1, tag_type="aside"
    )

    html = render_page()

    assert (
        '<div class="milton-section milton-section--theme-dark milton-section--padding-top">'
        in html
    )
    assert '<div class="milton-section__inner">' in html
    assert (
        '<div class="milton-row milton-row--columns-3 milton-row--gap-md '
        'milton-row--align-center milton-row--reverse custom" data-test="row">' in html
    )
    assert '<aside class="milton-column milton-column--span-2 milton-column--offset-1">' in html
    # The structural stylesheet is pulled in once, however many plugins use it.
    assert html.count("milton/milton.css") == 1


def test_hidden_section_is_not_rendered(placeholder, render_page):
    section = add_plugin(placeholder, "MiltonSectionPlugin", "en", hidden=True)
    add_plugin(placeholder, "MiltonRowPlugin", "en", target=section)

    html = render_page()

    assert "milton-section" not in html
    assert "milton-row" not in html
    assert section.add_structureboard_classes() == "cms-plugin-inactive"


def test_section_type_selects_the_template(placeholder, render_page, settings):
    settings.MILTON_SECTION_TYPES = [
        ("default", "Default", "milton/plugins/section.html"),
        ("Narrow Page", "Narrow", "narrow_section.html"),
    ]
    add_plugin(placeholder, "MiltonSectionPlugin", "en", section_type="Narrow Page")

    html = render_page()

    assert "narrow-section-template" in html
    assert "milton-section--type-narrow-page" in html


def test_row_and_column_themes(placeholder, render_page):
    row = add_plugin(placeholder, "MiltonRowPlugin", "en", theme="dark")
    add_plugin(placeholder, "MiltonColumnPlugin", "en", target=row, theme="light", span=2)
    add_plugin(placeholder, "MiltonColumnPlugin", "en", target=row)

    html = render_page()

    assert '<div class="milton-row milton-row--theme-dark">' in html
    assert '<div class="milton-column milton-column--theme-light milton-column--span-2">' in html
    assert '<div class="milton-column">' in html


def test_flex_modifiers(placeholder, render_page):
    add_plugin(
        placeholder,
        "MiltonFlexPlugin",
        "en",
        direction="column-reverse",
        justify="between",
        wrap=True,
        width="fit",
    )

    assert (
        '<div class="milton-flex milton-flex--column-reverse milton-flex--justify-between '
        'milton-flex--wrap milton-flex--fit">' in render_page()
    )


def test_picture_renders_a_responsive_image(placeholder, render_page, make_image):
    image = make_image(1600, 1200, default_alt_text="A blue rectangle", default_caption="Stock")
    add_plugin(
        placeholder,
        "MiltonPicturePlugin",
        "en",
        image=image,
        size_set="teaser",
        link={"external_link": "https://example.com/"},
        link_target="_blank",
    )

    html = render_page()

    assert '<figure class="milton-picture">' in html
    assert 'class="milton-image milton-picture__image"' in html
    assert 'width="800" height="400"' in html
    assert 'alt="A blue rectangle"' in html
    assert 'loading="lazy" decoding="async"' in html
    assert " 480w," in html and " 800w" in html
    assert '<a class="milton-picture__link" href="https://example.com/" target="_blank"' in html
    assert '<figcaption class="milton-picture__caption">Stock</figcaption>' in html


def test_picture_without_image_renders_nothing(placeholder, render_page):
    add_plugin(placeholder, "MiltonPicturePlugin", "en")
    assert "milton-picture" not in render_page()


def test_collapsible_with_trigger_text(placeholder, render_page):
    collapsible = add_plugin(
        placeholder,
        "MiltonCollapsiblePlugin",
        "en",
        trigger_text="More <details>",
        is_open=True,
        group="faq",
        anchor="shipping",
    )
    add_plugin(placeholder, "MiltonFlexPlugin", "en", target=collapsible, label="content")

    html = render_page()

    assert '<milton-collapsible class="milton-collapsible" group="faq" id="shipping" open>' in html
    assert (
        '<div slot="trigger" class="milton-collapsible__trigger">More &lt;details&gt;</div>' in html
    )
    assert html.index("milton-collapsible__content") < html.index("milton-flex")
    assert html.count('src="/static/milton/milton.js"') == 1


def test_collapsible_trigger_plugin_replaces_the_text(placeholder, render_page):
    collapsible = add_plugin(
        placeholder, "MiltonCollapsiblePlugin", "en", trigger_text="Fallback text"
    )
    trigger = add_plugin(placeholder, "MiltonCollapsibleTriggerPlugin", "en", target=collapsible)
    add_plugin(
        placeholder, "MiltonFlexPlugin", "en", target=trigger, attributes={"id": "in-trigger"}
    )
    add_plugin(
        placeholder, "MiltonFlexPlugin", "en", target=collapsible, attributes={"id": "in-body"}
    )

    html = render_page()

    assert "Fallback text" not in html
    trigger_at = html.index('slot="trigger"')
    content_at = html.index("milton-collapsible__content")
    assert trigger_at < html.index('id="in-trigger"') < content_at < html.index('id="in-body"')
    assert '<milton-collapsible class="milton-collapsible">' in html


@pytest.mark.parametrize("columns", [0, 13])
def test_row_rejects_column_counts_outside_the_grid(columns):
    with pytest.raises(ValidationError) as error:
        Row(columns=columns).clean()
    assert "columns" in error.value.message_dict


def test_column_span_and_offset_must_fit_the_grid(settings):
    settings.MILTON_GRID_COLUMNS = 8
    Column(span=6, offset=2).clean()
    with pytest.raises(ValidationError) as error:
        Column(span=6, offset=3).clean()
    assert "offset" in error.value.message_dict
    with pytest.raises(ValidationError):
        Column(span=9).clean()
