import pytest
from django.template import Context, Template

from milton.images import (
    Size,
    SizeSet,
    build_image,
    candidate_widths,
    fit_within,
    get_image_caption,
    get_size_set,
    get_size_set_choices,
    sizes_attribute,
    target_dimensions,
)


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, (1600, 1200)),
        ({"width": 800}, (800, 600)),
        ({"height": 300}, (400, 300)),
        ({"aspect_ratio": 2}, (1600, 800)),
        ({"width": 800, "aspect_ratio": 2}, (800, 400)),
        ({"height": 400, "aspect_ratio": 2}, (800, 400)),
        ({"width": 500, "height": 500}, (500, 500)),
        # Width and aspect ratio win over a height given as well.
        ({"width": 800, "height": 999, "aspect_ratio": 2}, (800, 400)),
    ],
)
def test_target_dimensions(kwargs, expected):
    assert target_dimensions(1600, 1200, **kwargs) == expected


def test_size_sets_come_from_settings(db):
    assert get_size_set_choices() == [
        ("teaser", "Teaser"),
        ("square", "Square"),
        ("banner", "Banner"),
    ]
    assert get_size_set("teaser").aspect_ratio == 2
    assert get_size_set("") is None
    assert get_size_set("does-not-exist") is None


def test_build_image_without_image():
    assert build_image(None) is None


def test_build_image_without_size_set_uses_breakpoints(make_image):
    rendered = build_image(make_image(1600, 1200))

    assert (rendered.width, rendered.height) == (1600, 1200)
    # The MILTON_BREAKPOINTS widths, once and twice as large, below the image's
    # own width; widths within a fifth of the next larger one are left out.
    assert [c.width for c in rendered.candidates] == [480, 768, 1024, 1600]
    # As wide as the screen, up to the image's own width.
    assert rendered.sizes == "(max-width: 1600px) 100vw, 1600px"
    assert rendered.srcset.count(" 480w") == 1
    assert rendered.sources == ()


def test_build_image_offers_a_large_image_in_steps(make_image):
    rendered = build_image(make_image(3000, 2000))

    # A 1920px screen gets the 2048px file, not the 3000px original.
    assert [c.width for c in rendered.candidates] == [480, 768, 1024, 1536, 2048, 3000]
    assert rendered.sizes == "(max-width: 3000px) 100vw, 3000px"


def test_build_image_crops_to_the_size_set(make_image):
    rendered = build_image(make_image(1600, 1200), "teaser")

    assert (rendered.width, rendered.height) == (800, 400)
    # 1600 is the 800px image for screens with twice the pixel density.
    assert [c.width for c in rendered.candidates] == [480, 800, 960, 1600]
    assert rendered.sizes == "(max-width: 800px) 100vw, 800px"
    assert "800x400" in rendered.src
    assert "1600x800" in rendered.srcset


def test_build_image_uses_explicit_sizes(make_image):
    rendered = build_image(make_image(1600, 1200), "square")

    assert (rendered.width, rendered.height) == (600, 600)
    # Each size once and twice as large; a 1200px square is all the file has.
    assert [c.width for c in rendered.candidates] == [300, 450, 600, 900, 1200]
    assert rendered.sizes == (
        "(max-width: 300px) 100vw, (max-width: 480px) 300px, (max-width: 1024px) 450px, 600px"
    )
    # All sizes are the same crop, so one srcset serves them.
    assert rendered.sources == ()


def test_build_image_small_image_has_no_srcset(make_image):
    rendered = build_image(make_image(300, 200))

    assert rendered.candidates == ()
    assert rendered.sizes == ""
    assert (rendered.width, rendered.height) == (300, 200)


def test_build_image_never_enlarges_a_small_image(make_image):
    # The teaser size set asks for 800 x 400.
    rendered = build_image(make_image(300, 200), "teaser")

    assert (rendered.width, rendered.height) == (300, 150)
    assert "300x150" in rendered.src
    assert rendered.candidates == ()


def test_build_image_limits_the_double_size_to_the_file(make_image):
    rendered = build_image(make_image(1000, 750), "teaser")

    assert (rendered.width, rendered.height) == (800, 400)
    # Twice 800 is more than the file has, so the largest candidate is 1000.
    assert [c.width for c in rendered.candidates] == [480, 800, 1000]
    assert "1000x500" in rendered.srcset


ART_DIRECTED = SizeSet(
    width=800,
    aspect_ratio=2,
    sizes=(
        Size(max_width=480, width=440, aspect_ratio=1),
        Size(max_width=1024, width=640),
    ),
)


def test_build_image_makes_sources_for_sizes_with_another_crop(make_image):
    rendered = build_image(make_image(1600, 1200), ART_DIRECTED)

    assert (rendered.width, rendered.height) == (800, 400)
    assert [c.width for c in rendered.candidates] == [800, 1600]
    assert rendered.sizes == "(max-width: 800px) 100vw, 800px"

    phone, tablet = rendered.sources
    assert (phone.media, phone.width, phone.height) == ("(max-width: 480px)", 440, 440)
    assert [c.width for c in phone.candidates] == [440, 880]
    assert "440x440" in phone.srcset and "880x880" in phone.srcset
    assert phone.sizes == "(max-width: 440px) 100vw, 440px"
    # A size that keeps the proportions still gets a source once another one
    # does not: the sources are tried in order, narrowest screen first.
    assert (tablet.media, tablet.width, tablet.height) == ("(max-width: 1024px)", 640, 320)
    assert [c.width for c in tablet.candidates] == [640, 1280]
    # The square crop never ends up in the srcset of the wide one.
    assert "440x440" not in rendered.srcset


def test_image_tag_renders_a_picture_only_for_sizes_with_another_crop(make_image):
    image = make_image(1600, 1200)
    template = Template("{% load milton %}{% milton_image image size_set %}")

    plain = template.render(Context({"image": image, "size_set": "square"}))
    assert plain.startswith('<img class="milton-image"')
    assert "<picture" not in plain

    html = template.render(Context({"image": image, "size_set": ART_DIRECTED}))
    assert html.startswith('<picture class="milton-image-set"><source media="(max-width: 480px)"')
    assert html.count("<source ") == 2
    assert 'sizes="(max-width: 440px) 100vw, 440px" width="440" height="440">' in html
    assert '<img class="milton-image"' in html
    assert html.strip().endswith("</picture>")


@pytest.mark.parametrize(
    ("display_widths", "limit", "keep", "expected"),
    [
        ([800], 3000, {800, 1600}, [800, 1600]),
        # Capped at what the file has.
        ([800], 1000, {800, 1000}, [800, 1000]),
        ([800], 800, {800}, [800]),
        # 768, 1440 and 1536 are within a fifth of the next larger width.
        ([768, 800, 1440], 3000, set(), [800, 1600, 2880]),
        # A width that must stay does, however close its neighbour is.
        ([768, 800], 3000, {768}, [768, 800, 1600]),
    ],
)
def test_candidate_widths(display_widths, limit, keep, expected):
    assert candidate_widths(display_widths, limit, keep) == expected


@pytest.mark.parametrize(
    ("steps", "base_width", "expected"),
    [
        ([], 800, "(max-width: 800px) 100vw, 800px"),
        # An image wider than its screens fills them.
        ([(None, 480, 600)], 800, "(max-width: 480px) 100vw, (max-width: 800px) 100vw, 800px"),
        (
            [(None, 480, 300), (None, 1024, 450)],
            600,
            "(max-width: 300px) 100vw, (max-width: 480px) 300px, (max-width: 1024px) 450px, 600px",
        ),
        (
            [(None, 480, 300), (None, 1024, 700)],
            1200,
            "(max-width: 300px) 100vw, (max-width: 480px) 300px, (max-width: 700px) 100vw, "
            "(max-width: 1024px) 700px, (max-width: 1200px) 100vw, 1200px",
        ),
        # Screens from a width: narrower than the image they are filled.
        (
            [(769, None, 1000)],
            600,
            "(min-width: 769px) and (max-width: 1000px) 100vw, (min-width: 769px) 1000px, "
            "(max-width: 600px) 100vw, 600px",
        ),
        # A range of screens, which the image is narrower than throughout.
        (
            [(481, 768, 400)],
            600,
            "(min-width: 481px) and (max-width: 768px) 400px, (max-width: 600px) 100vw, 600px",
        ),
        # A range the image is wider than.
        (
            [(481, 768, 900)],
            1200,
            "(min-width: 481px) and (max-width: 768px) 100vw, (max-width: 1200px) 100vw, 1200px",
        ),
    ],
)
def test_sizes_attribute(steps, base_width, expected):
    assert sizes_attribute(steps, base_width) == expected


def test_fit_within_only_scales_down():
    assert fit_within(800, 400, 1600, 1200) == (800, 400)
    assert fit_within(800, 400, 300, 200) == (300, 150)
    assert fit_within(400, 800, 1600, 600) == (300, 600)


def test_build_image_accepts_a_size_set_object(make_image):
    rendered = build_image(make_image(1600, 1200), SizeSet(width=400))
    assert (rendered.width, rendered.height) == (400, 300)


def test_build_image_falls_back_to_the_original_when_thumbnails_fail(make_image, monkeypatch):
    image = make_image(1600, 1200)

    def broken(*args, **kwargs):
        raise OSError("storage is down")

    monkeypatch.setattr("milton.images.get_thumbnailer", broken)
    rendered = build_image(image, "teaser")

    assert rendered.src == image.url
    assert rendered.candidates == ()


def test_image_caption_prefers_the_override(make_image):
    image = make_image(default_caption="From the file", author="Someone")
    assert get_image_caption(image, "  Explicit  ") == "Explicit"
    assert get_image_caption(image, "") == "From the file"
    image.default_caption = ""
    assert get_image_caption(image) == "Someone"
    assert get_image_caption(None) == ""
