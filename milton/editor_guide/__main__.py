"""``python -m milton.editor_guide <directory>`` copies the editor guide there."""

import argparse

from . import copy_editor_guide


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m milton.editor_guide",
        description="Copy milton's editor guide into a directory of a Sphinx project.",
    )
    parser.add_argument("target", help="Directory for the guide. A previous copy is replaced.")
    options = parser.parse_args(argv)
    try:
        target = copy_editor_guide(options.target)
    except FileExistsError as error:
        parser.exit(1, f"{error}\n")
    print(f"Editor guide copied to {target}")


if __name__ == "__main__":
    main()
