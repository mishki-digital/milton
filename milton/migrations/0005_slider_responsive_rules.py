import django.core.validators
import django.db.models.deletion
from django.db import migrations, models

# What a slider's rule for "screens up to" a breakpoint could set before.
OLD_FIELDS = ("slides_per_view", "space_between", "slides_offset_before", "slides_offset_after")


def to_responsive_rules(apps, schema_editor):
    """Every old rule becomes a rule for its breakpoint "and lower"."""
    Old = apps.get_model("milton", "SliderBreakpoint")
    Rule = apps.get_model("milton", "SliderResponsiveRule")
    for old in Old.objects.using(schema_editor.connection.alias):
        settings = {
            name: getattr(old, name) for name in OLD_FIELDS if getattr(old, name) not in (None, "")
        }
        if settings:
            Rule.objects.using(schema_editor.connection.alias).create(
                slider_id=old.slider_id,
                breakpoint_id=old.breakpoint_id,
                applies_to="lower",
                settings=settings,
            )


def to_slider_breakpoints(apps, schema_editor):
    """
    Back again, as far as the old rows can hold it: the rules for a
    breakpoint "and lower", and of those the four settings they knew.
    """
    Old = apps.get_model("milton", "SliderBreakpoint")
    Rule = apps.get_model("milton", "SliderResponsiveRule")
    for rule in Rule.objects.using(schema_editor.connection.alias).filter(applies_to="lower"):
        values = {name: rule.settings[name] for name in OLD_FIELDS if name in rule.settings}
        if values:
            Old.objects.using(schema_editor.connection.alias).create(
                slider_id=rule.slider_id, breakpoint_id=rule.breakpoint_id, **values
            )


class Migration(migrations.Migration):
    dependencies = [
        ("milton", "0004_image_size_applies_to"),
    ]

    operations = [
        migrations.AddField(
            model_name="slider",
            name="slides_per_group",
            field=models.PositiveIntegerField(
                default=1,
                help_text="Number of slides that move at a time.",
                validators=[django.core.validators.MinValueValidator(1)],
                verbose_name="Slides per group",
            ),
        ),
        migrations.AlterField(
            model_name="imagesize",
            name="breakpoint",
            field=models.ForeignKey(
                help_text="The screens this is for.",
                on_delete=django.db.models.deletion.CASCADE,
                related_name="+",
                to="milton.breakpoint",
                verbose_name="Breakpoint",
            ),
        ),
        migrations.CreateModel(
            name="SliderResponsiveRule",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                (
                    "breakpoint",
                    models.ForeignKey(
                        help_text="The screens this is for.",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="+",
                        to="milton.breakpoint",
                        verbose_name="Breakpoint",
                    ),
                ),
                (
                    "applies_to",
                    models.CharField(
                        choices=[("lower", "and lower"), ("above", "and above"), ("only", "only")],
                        default="lower",
                        help_text=(
                            "And lower: the screens of the breakpoint and all narrower ones. "
                            "And above: its screens and all wider ones. Only: its screens alone."
                        ),
                        max_length=8,
                        verbose_name="Applies to",
                    ),
                ),
                (
                    "slider",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="responsive_rules",
                        to="milton.slider",
                    ),
                ),
                (
                    "settings",
                    models.JSONField(
                        default=dict,
                        help_text="What is different on these screens.",
                        verbose_name="Settings",
                    ),
                ),
            ],
            options={
                "verbose_name": "Responsive rule",
                "verbose_name_plural": "Responsive rules",
                "ordering": ["breakpoint__max_width", "applies_to"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("slider", "breakpoint", "applies_to"),
                        name="milton_slider_rule_unique",
                    )
                ],
            },
        ),
        migrations.RunPython(to_responsive_rules, to_slider_breakpoints),
        migrations.DeleteModel(
            name="SliderBreakpoint",
        ),
    ]
