from django import forms
from django.core import checks
from django.core.management import call_command

from milton.checks import check_settings
from milton.models import ResponsiveImage, Section


def field(name):
    return Section._meta.get_field(name)


def test_type_field_is_hidden_with_a_single_option():
    assert isinstance(field("section_type").formfield().widget, forms.HiddenInput)


def test_type_field_becomes_a_select_with_several_options(settings):
    settings.MILTON_SECTION_TYPES = [
        ("default", "Default", "milton/plugins/section.html"),
        ("narrow", "Narrow", "narrow_section.html"),
    ]
    formfield = field("section_type").formfield(widget=forms.TextInput)

    assert isinstance(formfield, forms.ChoiceField)
    assert formfield.choices == [("default", "Default"), ("narrow", "Narrow")]
    assert Section(section_type="narrow").get_section_type_template() == "narrow_section.html"
    assert Section(section_type="gone").get_section_type_template(default="x.html") == "x.html"


def test_theme_field_offers_a_blank_choice():
    # tests.settings configures two section themes.
    formfield = field("theme").formfield()
    assert formfield.choices == [("", "---------"), ("light", "Light"), ("dark", "Dark")]


def test_theme_field_is_hidden_without_themes(settings):
    settings.MILTON_SECTION_THEMES = []
    assert isinstance(field("theme").formfield().widget, forms.HiddenInput)


def test_option_labels_are_derived_from_bare_strings(settings):
    settings.MILTON_SECTION_THEMES = ["deep_blue"]
    assert field("theme").formfield().choices == [("", "---------"), ("deep_blue", "Deep Blue")]


def test_size_set_field_lists_size_sets(settings, db):
    size_set = ResponsiveImage._meta.get_field("size_set")
    assert size_set.formfield().choices == [
        ("", "---------"),
        ("teaser", "Teaser"),
        ("square", "Square"),
        ("banner", "Banner"),
    ]
    settings.MILTON_SIZE_SETS = {}
    formfield = size_set.formfield()
    assert formfield.widget.is_hidden
    assert formfield.widget.render("size_set", "") == '<input type="hidden" name="size_set">'


def test_settings_checks(settings):
    assert check_settings(None) == []

    settings.MILTON_GRID_COLUMNS = 16
    settings.MILTON_SECTION_TYPES = [("default", "Default")]
    settings.MILTON_SIZE_SETS = {"teaser": {"sizes": [{"width": 300}]}}
    settings.MILTON_ROW_THEMES = ["dark", ("light", "Light", "extra")]
    ids = {message.id for message in check_settings(None)}

    assert ids == {"milton.W001", "milton.E003", "milton.E005", "milton.E006"}
    assert sum(message.id == "milton.E006" for message in check_settings(None)) == 1
    assert all(isinstance(message, checks.CheckMessage) for message in check_settings(None))


def test_no_migrations_are_missing(db):
    call_command("makemigrations", "milton", check=True, dry_run=True)


def test_changing_settings_needs_no_migration(db, settings):
    settings.MILTON_SECTION_THEMES = [("another", "Another")]
    settings.MILTON_SECTION_TYPES = [("a", "A", "a.html"), ("b", "B", "b.html")]
    call_command("makemigrations", "milton", check=True, dry_run=True)
