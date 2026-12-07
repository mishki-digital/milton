from pathlib import Path

import pytest

import milton

ROOT = Path(milton.__file__).resolve().parent.parent


@pytest.mark.parametrize("path", ["README.md", "docs/source/developer/installation.rst"])
def test_install_instructions_pin_the_current_version(path):
    """The requirements.txt and uv examples name the version in milton/__init__.py."""
    text = (ROOT / path).read_text(encoding="utf-8")
    version = milton.__version__

    assert f"milton.git@v{version}\n" in text
    assert f'"milton=={version}"' in text
    assert f'milton.git", tag = "v{version}" }}' in text
    assert f"--tag v{version}" in text
    assert f"The current version is {version}, tagged" in text


def test_readme_badge_shows_the_current_version():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    version = milton.__version__

    assert f"[![Version {version}](https://img.shields.io/badge/version-{version}-blue)]" in text
