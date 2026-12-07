from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ...scss import build_scss


class Command(BaseCommand):
    help = (
        "Write the site's breakpoints, grid and gaps as an SCSS module, with a "
        "mixin for the screens of a breakpoint. Without a path, print it."
    )

    def add_arguments(self, parser):
        parser.add_argument("path", nargs="?", help="The file to write, such as _milton.scss.")
        parser.add_argument(
            "--check",
            action="store_true",
            help="Write nothing; fail if the file is missing or out of date.",
        )

    def handle(self, *args, path=None, check=False, **options):
        scss = build_scss()
        if check:
            if not path:
                raise CommandError("--check needs the path of the file.")
            file = Path(path)
            if not file.exists() or file.read_text(encoding="utf-8") != scss:
                raise CommandError(
                    f"{path} is out of date: run `python manage.py milton_scss {path}`."
                )
            self.stdout.write(f"{path} is up to date.")
            return
        if not path:
            self.stdout.write(scss, ending="")
            return
        file = Path(path)
        file.parent.mkdir(parents=True, exist_ok=True)
        # newline="\n": the same bytes on every system, for --check in CI.
        with file.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(scss)
        self.stdout.write(f"Wrote {path}.")
