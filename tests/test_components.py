"""Divider, card, hero and responsive image overlay."""

import datetime

from cms.api import add_plugin
from cms.plugin_pool import plugin_pool


def test_divider(placeholder, render_page):
    add_plugin(placeholder, "DividerPlugin", "en", attributes={"class": "wide"})
    assert '<hr class="divider wide">' in render_page()


def test_card_with_image_link_and_children(placeholder, render_page, make_image, settings):
    settings.MILTON_CARD_THEMES = [("dark", "Dark")]
    image = make_image(1600, 1200, default_alt_text="A blue rectangle", default_caption="Stock")
    card = add_plugin(
        placeholder,
        "CardPlugin",
        "en",
        image=image,
        size_set="teaser",
        theme="dark",
        date=datetime.date(2026, 3, 9),
        link={"external_link": "https://example.com/"},
    )
    add_plugin(placeholder, "FlexPlugin", "en", target=card, attributes={"id": "in-card"})

    html = render_page()

    assert '<div class="card card-theme-dark">' in html
    assert '<a class="card-link" href="https://example.com/">' in html
    assert '<figure class="card-media">' in html
    assert 'class="image card-image"' in html
    assert 'width="800" height="400"' in html
    assert 'alt="A blue rectangle"' in html
    assert '<figcaption class="card-caption">Stock</figcaption>' in html
    assert '<time class="card-date" datetime="2026-03-09">' in html
    assert html.index("card-content") < html.index('id="in-card"')


def test_card_without_image_or_link(placeholder, render_page):
    add_plugin(placeholder, "CardPlugin", "en")

    html = render_page()

    assert '<div class="card">' in html
    assert "card-media" not in html
    assert "card-link" not in html
    assert "<time" not in html


def test_card_type_selects_the_template(placeholder, render_page, settings):
    settings.MILTON_CARD_TYPES = [
        ("default", "Default", "milton/plugins/card.html"),
        ("news", "News", "narrow_section.html"),
    ]
    add_plugin(placeholder, "CardPlugin", "en", card_type="news")
    assert "narrow-section-template" in render_page()


def test_hero_with_image(placeholder, render_page, make_image, settings):
    settings.MILTON_HERO_THEMES = ["dark"]
    hero = add_plugin(
        placeholder,
        "HeroPlugin",
        "en",
        image=make_image(1600, 1200),
        alt_text="Skyline",
        theme="dark",
        full_height=True,
    )
    add_plugin(placeholder, "FlexPlugin", "en", target=hero, attributes={"id": "in-hero"})

    html = render_page()

    assert '<div class="hero hero-theme-dark hero-full-height">' in html
    assert 'class="image hero-image"' in html
    assert 'alt="Skyline" loading="eager"' in html
    assert "<video" not in html
    assert html.index("hero-media") < html.index("hero-content")
    assert html.index("hero-content") < html.index('id="in-hero"')


def test_hero_with_video_and_link(placeholder, render_page, make_image):
    poster = make_image(800, 600, name="poster.jpg")
    add_plugin(
        placeholder,
        "HeroPlugin",
        "en",
        video_url="https://example.com/loop.mp4",
        video_type="video/mp4",
        video_poster=poster,
        link={"external_link": "https://example.com/more"},
        link_target="_blank",
    )

    html = render_page()

    assert (
        f'<video class="hero-video" autoplay muted loop playsinline poster="{poster.url}">' in html
    )
    assert '<source src="https://example.com/loop.mp4" type="video/mp4">' in html
    assert (
        '<a class="hero-link" href="https://example.com/more" target="_blank" '
        'rel="noopener">' in html
    )


def test_hero_without_media_has_no_media_layer(placeholder, render_page):
    add_plugin(placeholder, "HeroPlugin", "en")

    html = render_page()

    assert '<div class="hero">' in html
    assert "hero-media" not in html


def test_responsive_image_overlay(placeholder, render_page, make_image, settings):
    settings.MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES = [("dark", "Dark")]
    responsive_image = add_plugin(
        placeholder,
        "ResponsiveImagePlugin",
        "en",
        image=make_image(),
        caption="A caption",
        link={"external_link": "https://example.com/"},
    )
    overlay = add_plugin(
        placeholder,
        "ResponsiveImageOverlayPlugin",
        "en",
        target=responsive_image,
        placement="bottom-left",
        theme="dark",
    )
    add_plugin(placeholder, "FlexPlugin", "en", target=overlay, attributes={"id": "badge"})

    html = render_page()

    overlay_class = (
        '<div class="responsive-image-overlay responsive-image-overlay-bottom-left '
        'responsive-image-overlay-theme-dark">'
    )
    assert overlay_class in html
    # The overlay sits in the image's box: after the link, before the caption.
    assert (
        html.index('<div class="responsive-image-media">')
        < html.index("</a>")
        < html.index(overlay_class)
        < html.index('id="badge"')
        < html.index("<figcaption")
    )


def test_responsive_image_overlay_defaults_to_the_center(placeholder, render_page, make_image):
    responsive_image = add_plugin(placeholder, "ResponsiveImagePlugin", "en", image=make_image())
    add_plugin(placeholder, "ResponsiveImageOverlayPlugin", "en", target=responsive_image)

    assert '<div class="responsive-image-overlay responsive-image-overlay-center">' in render_page()


def test_overlays_belong_to_responsive_images():
    assert plugin_pool.get_plugin("ResponsiveImageOverlayPlugin").parent_classes == [
        "ResponsiveImagePlugin"
    ]
    assert plugin_pool.get_plugin("ResponsiveImagePlugin").child_classes == [
        "ResponsiveImageOverlayPlugin"
    ]
