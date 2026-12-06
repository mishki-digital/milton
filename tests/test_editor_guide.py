import pytest

from milton.editor_guide import MARKER, SOURCE, copy_editor_guide


def test_copies_the_guide(tmp_path):
    target = copy_editor_guide(tmp_path / "docs" / "plugins")
    assert (target / "index.rst").is_file()
    assert (target / "layout" / "row.rst").is_file()
    assert (target / "images" / "row" / "form.png").is_file()
    assert (target / MARKER).is_file()


def test_copy_replaces_an_earlier_copy(tmp_path):
    target = copy_editor_guide(tmp_path / "plugins")
    (target / "stale.rst").write_text("gone", encoding="utf-8")
    copy_editor_guide(target)
    assert not (target / "stale.rst").exists()
    assert (target / "index.rst").is_file()


def test_copy_accepts_an_empty_directory(tmp_path):
    target = tmp_path / "plugins"
    target.mkdir()
    copy_editor_guide(target)
    assert (target / "index.rst").is_file()


def test_copy_refuses_a_directory_of_other_files(tmp_path):
    target = tmp_path / "plugins"
    target.mkdir()
    (target / "mine.rst").write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError):
        copy_editor_guide(target)
    assert (target / "mine.rst").read_text(encoding="utf-8") == "keep"


def test_copy_refuses_a_file(tmp_path):
    target = tmp_path / "plugins"
    target.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError):
        copy_editor_guide(target)


def test_every_picture_a_page_uses_exists():
    for page in SOURCE.rglob("*.rst"):
        for line in page.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith((".. figure::", ".. image::")):
                picture = (page.parent / line.split("::", 1)[1].strip()).resolve()
                assert picture.is_file(), f"{page.name}: {picture} is missing"


def test_pages_do_not_name_the_package():
    for page in SOURCE.rglob("*.rst"):
        assert "milton" not in page.read_text(encoding="utf-8").lower(), page.name
