from io import BytesIO

import pytest
from cms.api import create_page
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from filer.models import Image as FilerImage
from PIL import Image as PILImage


@pytest.fixture(autouse=True)
def _media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture(autouse=True)
def _clear_cms_cache():
    # django CMS caches rendered pages and placeholders between requests.
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def make_image(db):
    """Create a filer image with real pixel data."""

    def make(width=1600, height=1200, name="photo.jpg", **kwargs):
        buffer = BytesIO()
        fmt = "PNG" if name.endswith(".png") else "JPEG"
        PILImage.new("RGB", (width, height), "#336699").save(buffer, fmt)
        upload = SimpleUploadedFile(name, buffer.getvalue())
        return FilerImage.objects.create(file=upload, original_filename=name, **kwargs)

    return make


@pytest.fixture
def breakpoints(db):
    """All breakpoints by name; those of the settings are there after migrate."""
    from milton.breakpoints import get_breakpoints

    return {breakpoint.name: breakpoint for breakpoint in get_breakpoints()}


@pytest.fixture
def page(db):
    return create_page("Test page", "page.html", "en")


@pytest.fixture
def placeholder(page):
    return page.get_placeholders("en").get(slot="content")


@pytest.fixture
def render_page(client, page):
    """Fetch the page as an anonymous visitor and return its HTML."""

    def render():
        response = client.get(page.get_absolute_url("en"))
        assert response.status_code == 200
        return response.content.decode()

    return render
