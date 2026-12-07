"""PageContentModel: placeholders on a page that is a Django view."""

import pytest
from cms.api import add_plugin
from cms.toolbar.utils import get_object_edit_url, get_object_structure_url
from django.apps import apps
from django.db import IntegrityError, transaction
from django.urls import reverse

from milton.checks import check_settings
from milton.models import PageContentModel


@pytest.fixture
def page_content(db):
    return PageContentModel.objects.create(
        language_code="en", page_name="articles", view_url_name="articles"
    )


def test_placeholder_is_created_when_first_asked_for(page_content):
    placeholder = page_content.header_content

    assert placeholder.slot == "header_content"
    assert placeholder.source == page_content
    assert page_content.get_placeholder("header_content") == placeholder
    assert page_content.additional_content.slot == "additional_content"
    assert page_content.placeholders.count() == 2


def test_slots_come_from_the_setting(page_content, settings):
    assert page_content.get_placeholder_slots() == ["header_content", "additional_content"]

    settings.MILTON_PAGE_CONTENT_SLOTS = ["intro"]

    assert page_content.get_placeholder_slots() == ["intro"]
    assert page_content.get_placeholder("intro").slot == "intro"


def test_slots_setting_is_checked(settings):
    settings.MILTON_PAGE_CONTENT_SLOTS = "intro"

    assert {message.id for message in check_settings(None)} == {"milton.E009"}


def test_one_object_per_page_name_and_language(page_content):
    PageContentModel.objects.create(language_code="de", page_name="articles")

    with pytest.raises(IntegrityError), transaction.atomic():
        PageContentModel.objects.create(language_code="en", page_name="articles")


def test_view_makes_its_page_content_once(client, db):
    url = reverse("articles")

    assert client.get(url).status_code == 200
    assert client.get(url).status_code == 200

    page_content = PageContentModel.objects.get()
    assert str(page_content) == "articles (en)"
    assert page_content.view_url_name == "articles"


def test_view_gets_a_url_name_it_did_not_have(client, db):
    PageContentModel.objects.create(language_code="en", page_name="articles")

    client.get(reverse("articles"))

    assert PageContentModel.objects.get().view_url_name == "articles"


def test_view_renders_the_plugins(client, page_content):
    add_plugin(page_content.header_content, "DividerPlugin", "en")

    html = client.get(reverse("articles")).content.decode()

    assert html.index('<hr class="divider">') < html.index("<h1>Articles</h1>")


def test_model_is_registered_with_the_toolbar():
    extension = apps.get_app_config("cms").cms_extension

    assert PageContentModel in extension.toolbar_enabled_models


def test_editing_shows_the_view(admin_client, page_content):
    add_plugin(page_content.additional_content, "DividerPlugin", "en")

    response = admin_client.get(get_object_edit_url(page_content))

    assert response.status_code == 200
    html = response.content.decode()
    assert "<h1>Articles</h1>" in html
    assert 'class="divider"' in html


@pytest.mark.parametrize("view_url_name", ["", "no-such-view"])
def test_editing_without_a_view_shows_the_placeholders(admin_client, view_url_name):
    page_content = PageContentModel.objects.create(
        language_code="en", page_name="footer", view_url_name=view_url_name
    )
    add_plugin(page_content.header_content, "DividerPlugin", "en")

    response = admin_client.get(get_object_edit_url(page_content))

    assert response.status_code == 200
    html = response.content.decode()
    assert "<title>footer (en)</title>" in html
    assert 'class="divider"' in html


def test_structure_board_lists_the_slots(admin_client, page_content):
    response = admin_client.get(get_object_structure_url(page_content))

    assert response.status_code == 200
    assert page_content.placeholders.count() == 2


def test_visitors_cannot_open_the_edit_page(client, page_content):
    response = client.get(get_object_edit_url(page_content))

    assert response.status_code != 200


def test_admin_lists_page_contents(admin_client, page_content):
    response = admin_client.get(reverse("admin:milton_pagecontentmodel_changelist"))

    assert response.status_code == 200
    assert b"articles" in response.content
