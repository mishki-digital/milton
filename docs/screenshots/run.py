"""
Regenerate the screenshots of the editor guide.

    python docs/screenshots/run.py              # all of them
    python docs/screenshots/run.py row slider   # only these scenes

Every picture under ``milton/editor_guide/source/images`` is made here, from
code: a scene builds a page with plugins in a temporary database, and a real
browser then photographs the plugin forms and the rendered page. Change a
form or a template, run this again, and the guide is up to date.

Needs the ``docs`` dependency group and a Chromium-based browser. Microsoft
Edge or Google Chrome are used if installed; otherwise run
``playwright install chromium`` once.
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import date
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / "milton" / "editor_guide" / "source" / "images"
LANGUAGE = "en"

TEXTS = [
    "We plan, build and look after gardens of every size, from a balcony to a park.",
    "Every project starts with a visit. We look at the soil, the light and what is there.",
    "Our team of twelve gardeners works all year, in every kind of weather.",
    "Ask us for a first conversation. It costs nothing and commits you to nothing.",
]


@dataclass
class Form:
    """The form of a plugin, as an editor sees it."""

    name: str
    plugin: int
    # Titles of folded sections to open first.
    open: tuple = ()
    width: int = 900
    # A CSS selector: take a picture of this part of the form alone.
    only: str = ""


@dataclass
class Example:
    """A page as visitors see it."""

    name: str
    url: str
    width: int = 1100
    # Draw outlines around sections, rows and columns.
    outlines: bool = False


@dataclass
class Admin:
    """A page of the administration, without its navigation."""

    name: str
    url: str
    width: int = 1000


@dataclass
class Structure:
    """A page's structure board."""

    name: str
    url: str
    width: int = 1100
    height: int = 690


class Builder:
    """Shortcuts for building pages of plugins."""

    def __init__(self):
        self.photos = [make_photo(index) for index in range(6)]

    def page(self, title):
        from cms.api import create_page

        page = create_page(title, "screenshots/page.html", LANGUAGE)
        return page, page.get_placeholders(LANGUAGE).get(slot="content")

    def add(self, placeholder, plugin, target=None, **fields):
        from cms.api import add_plugin

        return add_plugin(placeholder, plugin, LANGUAGE, target=target, **fields)

    def heading(self, placeholder, target, text):
        return self.add(placeholder, "SampleHeadingPlugin", target, text=text)

    def text(self, placeholder, target, index=0):
        return self.add(placeholder, "SampleTextPlugin", target, text=TEXTS[index % len(TEXTS)])

    def button(self, placeholder, target, text):
        return self.add(placeholder, "SampleButtonPlugin", target, text=text)

    def section(self, placeholder, **fields):
        return self.add(placeholder, "SectionPlugin", **fields)

    def columns(self, placeholder, row, count, **fields):
        return [self.add(placeholder, "ColumnPlugin", row, **fields) for _ in range(count)]

    @staticmethod
    def url(page):
        return page.get_absolute_url(LANGUAGE)


def make_photo(index):
    """A filer image with a simple landscape, so that crops are recognisable."""
    from django.core.files.uploadedfile import SimpleUploadedFile
    from filer.models import Image as FilerImage
    from PIL import Image, ImageDraw

    palettes = [
        ("#8ecae6", "#fefae0", "#52796f", "#354f52", "#ffb703"),
        ("#f4a261", "#fdf0d5", "#6d597a", "#355070", "#fff3b0"),
        ("#a8dadc", "#f1faee", "#588157", "#3a5a40", "#e9c46a"),
        ("#cdb4db", "#fff1e6", "#457b9d", "#1d3557", "#ffd166"),
        ("#90e0ef", "#f8f9fa", "#6a994e", "#386641", "#f2e8cf"),
        ("#ffcdb2", "#fff8f0", "#b5838d", "#6d6875", "#ffe5d9"),
    ]
    sky, horizon, hill, front, sun = palettes[index % len(palettes)]
    width, height = 2400, 1600
    image = Image.new("RGB", (width, height), sky)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, height * 0.55, width, height), fill=horizon)
    center = width * (0.3 + 0.08 * index)
    draw.ellipse((center - 170, 330, center + 170, 670), fill=sun)
    shift = index * 260
    draw.polygon(
        [
            (0, height),
            (0, 980),
            (500 + shift % 600, 760),
            (1150, 1000),
            (1700 - shift % 500, 720),
            (width, 940),
            (width, height),
        ],
        fill=hill,
    )
    draw.polygon(
        [
            (0, height),
            (0, 1280),
            (700, 1130),
            (1400 + shift % 400, 1330),
            (width, 1180),
            (width, height),
        ],
        fill=front,
    )
    buffer = BytesIO()
    image.save(buffer, "JPEG", quality=88)
    name = f"garden-{index + 1}.jpg"
    return FilerImage.objects.create(
        file=SimpleUploadedFile(name, buffer.getvalue()),
        original_filename=name,
        default_alt_text="A garden in front of hills",
    )


# -- Scenes ------------------------------------------------------------------
# Each builds what it needs and returns the pictures to take of it.


def scene_basics(b):
    from cms.toolbar.utils import get_object_structure_url

    page, ph = b.page("Structure")
    section = b.section(ph, label="Our services")
    row = b.add(ph, "RowPlugin", section, columns=3)
    for index, title in enumerate(("Planning", "Building", "Care")):
        column = b.add(ph, "ColumnPlugin", row)
        b.heading(ph, column, title)
        b.text(ph, column, index)
    url = get_object_structure_url(page.get_content_obj(LANGUAGE), language=LANGUAGE)
    return [Structure("basics/structure", url)]


def scene_section(b):
    page, ph = b.page("Section")
    first = b.section(ph, label="Introduction")
    b.heading(ph, first, "Gardens for every place")
    b.text(ph, first, 0)
    second = b.section(ph, label="Contact", theme="dark")
    b.heading(ph, second, "Talk to us")
    b.text(ph, second, 3)
    return [Example("section/example", b.url(page)), Form("section/form", second.pk)]


def scene_row(b):
    page, ph = b.page("Row")
    section = b.section(ph)
    wide = b.add(ph, "RowPlugin", section, gap="lg")
    for index, column in enumerate(b.columns(ph, wide, 2)):
        b.text(ph, column, index)
    thirds = b.add(ph, "RowPlugin", section, columns=3, label="Services")
    for index, column in enumerate(b.columns(ph, thirds, 3)):
        b.text(ph, column, index + 1)
    return [Example("row/example", b.url(page), outlines=True), Form("row/form", thirds.pk)]


def scene_column(b):
    page, ph = b.page("Column")
    section = b.section(ph)
    row = b.add(ph, "RowPlugin", section, columns=12)
    b.text(ph, b.add(ph, "ColumnPlugin", row, span=8), 0)
    b.text(ph, b.add(ph, "ColumnPlugin", row, span=4), 1)
    centred = b.add(ph, "RowPlugin", section, columns=12)
    column = b.add(
        ph,
        "ColumnPlugin",
        centred,
        span=6,
        offset=3,
        label="Intro",
        responsive=[rule("md", {"span": 12, "offset": 0})],
    )
    b.text(ph, column, 2)
    return [
        Example("column/example", b.url(page), outlines=True),
        Form("column/form", column.pk),
    ]


def scene_flex(b):
    page, ph = b.page("Flex layout")
    section = b.section(ph)
    line = b.add(ph, "FlexPlugin", section, justify="between", align="center", label="Buttons")
    for text in ("Planning", "Building", "Care"):
        b.button(ph, line, text)
    stack = b.add(ph, "FlexPlugin", section, direction="column", align="center")
    for text in ("Planning", "Building", "Care"):
        b.button(ph, stack, text)
    return [Example("flex/example", b.url(page), outlines=True), Form("flex/form", line.pk)]


def scene_divider(b):
    page, ph = b.page("Divider")
    section = b.section(ph)
    b.text(ph, section, 0)
    divider = b.add(ph, "DividerPlugin", section)
    b.text(ph, section, 1)
    return [
        Example("divider/example", b.url(page), width=800),
        Form("divider/form", divider.pk, open=("Responsive rules",)),
    ]


def scene_responsive_image(b):
    page, ph = b.page("Responsive image")
    responsive_image = b.add(
        ph,
        "ResponsiveImagePlugin",
        b.section(ph),
        image=b.photos[0],
        size_set="teaser",
        caption="The garden in early summer. Photo: Garden archive",
    )
    overlay_page, ph = b.page("Responsive image overlay")
    with_overlay = b.add(
        ph, "ResponsiveImagePlugin", b.section(ph), image=b.photos[1], size_set="teaser"
    )
    overlay = b.add(
        ph, "ResponsiveImageOverlayPlugin", with_overlay, placement="bottom-right", theme="badge"
    )
    b.add(ph, "SampleTextPlugin", overlay, text="New this spring")
    return [
        Example("responsive_image/example", b.url(page), width=860),
        Form("responsive_image/form", responsive_image.pk),
        Example("responsive_image/overlay", b.url(overlay_page), width=860),
        Form("responsive_image/overlay_form", overlay.pk),
    ]


def card_row(b, ph, section, titles):
    row = b.add(ph, "RowPlugin", section, columns=3)
    cards = []
    for index, title in enumerate(titles):
        card = b.add(
            ph,
            "CardPlugin",
            b.add(ph, "ColumnPlugin", row),
            image=b.photos[index % len(b.photos)],
            size_set="teaser",
            date=date(2026, 3 + index, 4 + 5 * index % 20),
        )
        b.heading(ph, card, title)
        b.text(ph, card, index)
        cards.append(card)
    return cards


def scene_card(b):
    page, ph = b.page("Card")
    cards = card_row(b, ph, b.section(ph), ("Spring planting", "A pond in a week", "Open day"))
    return [Example("card/example", b.url(page)), Form("card/form", cards[0].pk)]


def scene_hero(b):
    page, ph = b.page("Hero")
    hero = b.add(ph, "HeroPlugin", image=b.photos[2], size_set="wide", theme="dark")
    b.heading(ph, hero, "Gardens for every place")
    b.text(ph, hero, 0)
    b.button(ph, hero, "See our work")
    return [Example("hero/example", b.url(page)), Form("hero/form", hero.pk)]


def scene_collapsible(b):
    page, ph = b.page("Collapsible")
    row = b.add(ph, "RowPlugin", b.section(ph), columns=12)
    column = b.add(ph, "ColumnPlugin", row, span=8, offset=2)
    questions = (
        "When is the best time to plant?",
        "Do you also look after gardens?",
        "What does a first visit cost?",
    )
    collapsibles = []
    for index, question in enumerate(questions):
        collapsible = b.add(
            ph,
            "CollapsiblePlugin",
            column,
            trigger_text=question,
            group="faq",
            anchor="care" if index == 1 else "",
            is_open=index == 1,
        )
        b.text(ph, collapsible, index + 1)
        collapsibles.append(collapsible)
    return [
        Example("collapsible/example", b.url(page)),
        Form("collapsible/form", collapsibles[1].pk, open=("Advanced settings",)),
    ]


def get_breakpoint(name):
    from milton.breakpoints import get_breakpoints

    return {breakpoint.name: breakpoint for breakpoint in get_breakpoints()}[name]


def rule(breakpoint, settings, applies_to="lower"):
    """A responsive rule as plugins store it."""
    return {"breakpoint": breakpoint, "applies_to": applies_to, "settings": settings}


def scene_slider(b):
    page, ph = b.page("Slider")
    slider = b.add(
        ph,
        "SliderPlugin",
        b.section(ph),
        label="Gallery",
        slides_per_view="3",
        space_between=20,
        aspect_ratio="4:3",
        pagination="bullets",
        loop=False,
        responsive=[
            rule("md", {"slides_per_view": "1", "space_between": 0}),
            rule("sm", {"navigation": False}),
        ],
    )
    slides = [b.add(ph, "SlidePlugin", slider, image=photo) for photo in b.photos[:5]]
    return [
        Example("slider/example", b.url(page)),
        Form("slider/form", slider.pk),
        Form("slider/rules", slider.pk, only=".field-responsive_rules"),
        Form("slider/slide_form", slides[0].pk),
    ]


def scene_responsive(b):
    page, ph = b.page("Responsive rules")
    row = b.add(
        ph,
        "RowPlugin",
        b.section(ph),
        label="Services",
        columns=4,
        gap="lg",
        responsive=[
            rule("lg", {"columns": 2, "gap": "md"}),
            rule("sm", {"columns": 1}),
            rule("xl", {"gap": "xl"}, "above"),
        ],
    )
    for index, column in enumerate(b.columns(ph, row, 4)):
        b.heading(ph, column, f"Column {index + 1}")
    url = b.url(page)
    return [
        Example("responsive/wide", url, width=1280, outlines=True),
        Example("responsive/medium", url, width=900, outlines=True),
        Example("responsive/narrow", url, width=420, outlines=True),
        Form("responsive/form", row.pk),
        Form("responsive/rules", row.pk, only=".field-responsive_rules"),
    ]


def scene_cookbook(b):
    shots = []

    page, ph = b.page("Two columns")
    row = b.add(ph, "RowPlugin", b.section(ph))
    titles = ("Planning", "Building")
    for index, (column, title) in enumerate(zip(b.columns(ph, row, 2), titles, strict=True)):
        b.heading(ph, column, title)
        b.text(ph, column, index)
        b.text(ph, column, index + 2)
    shots.append(Example("cookbook/two_columns", b.url(page), outlines=True))

    page, ph = b.page("Wide and narrow")
    row = b.add(ph, "RowPlugin", b.section(ph), columns=12, gap="lg")
    main = b.add(ph, "ColumnPlugin", row, span=8)
    b.heading(ph, main, "Gardens for every place")
    for index in range(3):
        b.text(ph, main, index)
    side = b.add(ph, "ColumnPlugin", row, span=4)
    b.heading(ph, side, "Contact")
    b.text(ph, side, 3)
    shots.append(Example("cookbook/asymmetric", b.url(page), outlines=True))

    page, ph = b.page("Card grid")
    section = b.section(ph)
    titles = (
        "Spring planting",
        "A pond in a week",
        "Open day",
        "Roses",
        "Dry walls",
        "Winter care",
    )
    card_row(b, ph, section, titles)
    shots.append(Example("cookbook/card_grid", b.url(page)))

    page, ph = b.page("Image and text")
    row = b.add(
        ph,
        "RowPlugin",
        b.section(ph),
        reverse=True,
        align="center",
        gap="lg",
        responsive=[rule("sm", {"columns": 1, "reverse": False})],
    )
    image_column, text_column = b.columns(ph, row, 2)
    b.add(ph, "ResponsiveImagePlugin", image_column, image=b.photos[3], size_set="teaser")
    b.heading(ph, text_column, "A pond in a week")
    b.text(ph, text_column, 1)
    b.button(ph, text_column, "Read more")
    url = b.url(page)
    shots.append(Example("cookbook/image_and_text", url))
    shots.append(Example("cookbook/image_and_text_phone", url, width=420))
    return shots


def scene_sizes(b):
    from milton.models import ImageSize, ImageSizeSet

    portrait = ImageSizeSet.objects.create(
        label="Portrait", name="portrait", width=600, aspect_ratio="3:4"
    )
    ImageSize.objects.create(
        size_set=portrait, breakpoint=get_breakpoint("sm"), width=320, aspect_ratio="1:1"
    )
    ImageSize.objects.create(
        size_set=portrait, breakpoint=get_breakpoint("xl"), applies_to="above", width=800
    )
    ImageSizeSet.objects.create(label="Logo", name="logo", height=80)
    page, ph = b.page("Size sets")
    b.add(ph, "ResponsiveImagePlugin", b.section(ph), image=b.photos[2], size_set="portrait")
    admin = f"/{LANGUAGE}/admin/milton/imagesizeset/"
    return [
        Admin("sizes/list", admin),
        Admin("sizes/form", f"{admin}{portrait.pk}/change/"),
    ]


def scene_breakpoints(b):
    from milton.models import Breakpoint

    Breakpoint.objects.create(name="tablet", max_width=900)
    page, ph = b.page("Breakpoints")
    section = b.section(ph)
    b.add(ph, "RowPlugin", section, columns=4, responsive=[rule("tablet", {"columns": 2})])
    b.add(
        ph,
        "SliderPlugin",
        section,
        slides_per_view="3",
        responsive=[rule("tablet", {"slides_per_view": "2"})],
    )
    admin = f"/{LANGUAGE}/admin/milton/breakpoint/"
    return [
        Admin("breakpoints/list", admin),
        Admin("breakpoints/form", f"{admin}add/"),
    ]


SCENES = {
    "basics": scene_basics,
    "section": scene_section,
    "row": scene_row,
    "column": scene_column,
    "flex": scene_flex,
    "divider": scene_divider,
    "responsive_image": scene_responsive_image,
    "card": scene_card,
    "hero": scene_hero,
    "collapsible": scene_collapsible,
    "slider": scene_slider,
    "responsive": scene_responsive,
    "sizes": scene_sizes,
    "breakpoints": scene_breakpoints,
    "cookbook": scene_cookbook,
}

# Scenes that add something every other form would show as well, such as a
# breakpoint. Each of them gets a run, and so a database, of its own.
ALONE = ("breakpoints",)


# -- Taking the pictures -----------------------------------------------------

# Loads every image at once and waits for images, fonts and milton's elements.
SETTLE = """
async () => {
  for (const image of document.images) image.loading = "eager";
  await Promise.all([...document.images].map((image) => image.decode().catch(() => {})));
  await document.fonts.ready;
  const tags = ["milton-collapsible", "milton-slider", "milton-responsive-rules"];
  const names = tags.filter((name) => document.querySelector(name));
  await Promise.all(names.map((name) => customElements.whenDefined(name)));
}
"""

OPEN_SECTIONS = """
(titles) => {
  for (const details of document.querySelectorAll("fieldset details")) {
    const title = details.querySelector("summary").textContent.trim();
    if (titles.includes(title)) details.open = true;
  }
}
"""


def take(shot, base_url, visitor, editor, output):
    path = output / f"{shot.name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)

    if isinstance(shot, Form):
        editor.set_viewport_size({"width": shot.width, "height": 700})
        editor.goto(f"{base_url}/{LANGUAGE}/admin/cms/placeholder/edit-plugin/{shot.plugin}/")
        editor.wait_for_load_state("networkidle")
        editor.evaluate(OPEN_SECTIONS, list(shot.open))
        # The admin's elements, such as the responsive rules.
        editor.evaluate(SETTLE)
        if shot.only:
            editor.locator(shot.only).screenshot(path=str(path))
        else:
            editor.screenshot(path=str(path), full_page=True)
    elif isinstance(shot, Admin):
        editor.set_viewport_size({"width": shot.width, "height": 700})
        editor.goto(f"{base_url}{shot.url}")
        editor.wait_for_load_state("networkidle")
        editor.locator("#content").screenshot(path=str(path))
    elif isinstance(shot, Structure):
        editor.set_viewport_size({"width": shot.width, "height": shot.height})
        editor.goto(f"{base_url}{shot.url}")
        editor.wait_for_selector(".cms-structure .cms-draggable", state="visible")
        editor.wait_for_load_state("networkidle")
        # Nested plugins start folded away.
        editor.click(".cms-structure .cms-dragbar-expand-all")
        editor.mouse.move(0, 0)
        editor.wait_for_timeout(300)
        editor.screenshot(path=str(path))
    else:
        visitor.set_viewport_size({"width": shot.width, "height": 800})
        visitor.goto(f"{base_url}{shot.url}")
        visitor.wait_for_load_state("networkidle")
        if shot.outlines:
            visitor.evaluate("document.body.classList.add('outlines')")
        visitor.evaluate(SETTLE)
        if visitor.query_selector("milton-slider"):
            visitor.wait_for_selector("milton-slider .swiper-initialized")
        # Transitions of elements that start open.
        visitor.wait_for_timeout(400)
        visitor.locator("main").screenshot(path=str(path))

    compress(path)
    print(f"  {path.relative_to(ROOT)}")


def compress(path):
    """Reduce a screenshot to a palette: a fraction of the size, no visible loss."""
    from PIL import Image

    with Image.open(path) as image:
        image.convert("RGB").quantize(colors=256, dither=Image.Dither.NONE).save(
            path, optimize=True
        )


def launch(playwright):
    """An installed Edge or Chrome, else Playwright's own Chromium."""
    from playwright.sync_api import Error

    for channel in ("msedge", "chrome", None):
        try:
            return playwright.chromium.launch(channel=channel)
        except Error:
            if channel is None:
                raise


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def start_server(env, port, log):
    server = subprocess.Popen(
        [sys.executable, "-m", "django", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=ROOT,
        env=env,
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    for _ in range(100):
        if server.poll() is not None:
            break
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return server
        time.sleep(0.2)
    server.kill()
    raise RuntimeError(f"The demo server did not start; see {log.name}")


def editor_session():
    """A superuser and the session cookie value that logs it in."""
    from django.contrib.auth import (
        BACKEND_SESSION_KEY,
        HASH_SESSION_KEY,
        SESSION_KEY,
        get_user_model,
    )
    from django.contrib.sessions.backends.db import SessionStore

    user = get_user_model().objects.create_superuser("editor")
    session = SessionStore()
    session[SESSION_KEY] = str(user.pk)
    session[BACKEND_SESSION_KEY] = "django.contrib.auth.backends.ModelBackend"
    session[HASH_SESSION_KEY] = user.get_session_auth_hash()
    session.save()
    return session.session_key


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("scenes", nargs="*", metavar="scene", help=", ".join(SCENES))
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Where the pictures go.")
    options = parser.parse_args(argv)
    unknown = sorted(set(options.scenes) - set(SCENES))
    if unknown:
        parser.error(f"Unknown scene: {', '.join(unknown)}. Choose from {', '.join(SCENES)}.")

    scenes = options.scenes or list(SCENES)
    if len(scenes) > 1:
        for name in [name for name in scenes if name in ALONE]:
            subprocess.run(
                [sys.executable, str(Path(__file__)), name, "--output", str(options.output)],
                check=True,
            )
        scenes = [name for name in scenes if name not in ALONE]

    work_dir = Path(tempfile.mkdtemp(prefix="screenshots-"))
    paths = [str(ROOT), str(HERE.parent)]
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "screenshots.settings",
        "MILTON_SCREENSHOTS_DIR": str(work_dir),
        "PYTHONPATH": os.pathsep.join(paths),
    }
    os.environ.update(env)
    sys.path[:0] = paths

    import django
    from django.conf import settings
    from django.core.management import call_command

    django.setup()
    call_command("migrate", verbosity=0)

    # Everything that touches the database happens before the browser starts.
    builder = Builder()
    shots = []
    for name in scenes:
        shots += SCENES[name](builder)
    session_key = editor_session()
    cookie_name = settings.SESSION_COOKIE_NAME

    from playwright.sync_api import sync_playwright

    port = free_port()
    base_url = f"http://127.0.0.1:{port}"
    server = None
    try:
        with open(work_dir / "server.log", "w") as log:
            server = start_server(env, port, log)
            with sync_playwright() as playwright:
                browser = launch(playwright)
                options_ = {"color_scheme": "light", "locale": "en-GB"}
                visitor = browser.new_context(**options_).new_page()
                editor_context = browser.new_context(**options_)
                editor_context.add_cookies(
                    [{"name": cookie_name, "value": session_key, "url": base_url}]
                )
                editor = editor_context.new_page()
                print(f"Taking {len(shots)} pictures:")
                for shot in shots:
                    take(shot, base_url, visitor, editor, options.output)
                browser.close()
    finally:
        if server is not None:
            server.terminate()
            server.wait(timeout=10)
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
