from milton.helpers import build_attrs, join_classes


def test_join_classes_drops_empty_and_duplicate_names():
    assert join_classes("a b", None, "", "b c") == "a b c"


def test_build_attrs_merges_editor_class_with_plugin_classes():
    attrs = build_attrs({"class": "custom", "data-x": "1"}, ["milton-row", "milton-row--gap-md"])
    assert attrs == ' class="milton-row milton-row--gap-md custom" data-x="1"'


def test_build_attrs_extra_attributes():
    attrs = build_attrs({}, ["c"], id="faq", open=True, group="", hidden=False)
    assert attrs == ' class="c" id="faq" open'


def test_build_attrs_escapes_values():
    assert "&quot;" in build_attrs({"title": 'say "hi"'})
