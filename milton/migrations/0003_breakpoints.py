import re

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models

import milton.conf

# The models that said "screens up to" as a number of pixels, and now point
# at a breakpoint.
MODELS = ("SliderBreakpoint", "ImageSize")


def widths_to_breakpoints(apps, schema_editor):
    """Give every width in use a breakpoint, named as in the settings where it is one."""
    Breakpoint = apps.get_model("milton", "Breakpoint")
    configured = milton.conf.get_setting("MILTON_BREAKPOINTS")
    configured = configured if isinstance(configured, dict) else {}
    names = {width: name for name, width in reversed(configured.items())}
    for model_name in MODELS:
        model = apps.get_model("milton", model_name)
        for width in model.objects.values_list("max_width", flat=True).distinct():
            breakpoint = Breakpoint.objects.filter(max_width=width).order_by("pk").first()
            if breakpoint is None:
                # After the migrations, the sync marks those that are the site's own.
                breakpoint = Breakpoint.objects.create(
                    name=names.get(width, f"w{width}"), max_width=width
                )
            model.objects.filter(max_width=width).update(breakpoint=breakpoint)


def breakpoints_to_widths(apps, schema_editor):
    for model_name in MODELS:
        model = apps.get_model("milton", model_name)
        for row in model.objects.select_related("breakpoint"):
            model.objects.filter(pk=row.pk).update(max_width=row.breakpoint.max_width)


class Migration(migrations.Migration):

    dependencies = [
        ("milton", "0002_image_size_sets"),
    ]

    operations = [
        migrations.CreateModel(
            name="Breakpoint",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(help_text="A short name such as tablet: lowercase letters and digits. Plugins remember their rules by this name. It cannot be changed later.", max_length=32, unique=True, validators=[django.core.validators.RegexValidator(re.compile("^[a-z][a-z0-9]*$"), "Use lowercase letters and digits only, starting with a letter.")], verbose_name="Name")),
                ("max_width", models.PositiveIntegerField(help_text="The widest screen the breakpoint applies to, in pixels.", validators=[django.core.validators.MinValueValidator(1)], verbose_name="Screens up to")),
                ("from_settings", models.BooleanField(default=False, editable=False, verbose_name="Set by the site")),
            ],
            options={
                "verbose_name": "Breakpoint",
                "verbose_name_plural": "Breakpoints",
                "ordering": ["max_width", "name"],
            },
        ),
        # "Screens up to" becomes a breakpoint: add it, fill it from the widths, drop them.
        migrations.AddField(
            model_name="sliderbreakpoint",
            name="breakpoint",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="+", to="milton.breakpoint"),
        ),
        migrations.AddField(
            model_name="imagesize",
            name="breakpoint",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="+", to="milton.breakpoint"),
        ),
        # Optional for a moment, so that migrating backwards can add the columns again.
        migrations.AlterField(
            model_name="sliderbreakpoint",
            name="max_width",
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.AlterField(
            model_name="imagesize",
            name="max_width",
            field=models.PositiveIntegerField(null=True),
        ),
        migrations.RunPython(widths_to_breakpoints, breakpoints_to_widths),
        migrations.AlterModelOptions(
            name="sliderbreakpoint",
            options={"ordering": ["breakpoint__max_width"], "verbose_name": "Slider breakpoint", "verbose_name_plural": "Slider breakpoints"},
        ),
        migrations.AlterModelOptions(
            name="imagesize",
            options={"ordering": ["breakpoint__max_width"], "verbose_name": "Size for smaller screens", "verbose_name_plural": "Sizes for smaller screens"},
        ),
        migrations.RemoveConstraint(model_name="sliderbreakpoint", name="milton_slider_breakpoint_unique"),
        migrations.RemoveConstraint(model_name="imagesize", name="milton_image_size_unique"),
        migrations.RemoveField(model_name="sliderbreakpoint", name="max_width"),
        migrations.RemoveField(model_name="imagesize", name="max_width"),
        migrations.AlterField(
            model_name="sliderbreakpoint",
            name="breakpoint",
            field=models.ForeignKey(help_text="The rule applies to screens up to this width.", on_delete=django.db.models.deletion.CASCADE, related_name="+", to="milton.breakpoint", verbose_name="Screens up to"),
        ),
        migrations.AlterField(
            model_name="imagesize",
            name="breakpoint",
            field=models.ForeignKey(help_text="The size applies to screens up to this width.", on_delete=django.db.models.deletion.CASCADE, related_name="+", to="milton.breakpoint", verbose_name="Screens up to"),
        ),
        migrations.AddConstraint(
            model_name="sliderbreakpoint",
            constraint=models.UniqueConstraint(fields=("slider", "breakpoint"), name="milton_slider_breakpoint_unique"),
        ),
        migrations.AddConstraint(
            model_name="imagesize",
            constraint=models.UniqueConstraint(fields=("size_set", "breakpoint"), name="milton_image_size_unique"),
        ),
    ]
