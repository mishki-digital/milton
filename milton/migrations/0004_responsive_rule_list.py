"""
Responsive rules become a list, each rule with its breakpoint, the screens
of it and its settings; the slider's rules join that list.
"""


from django.db import migrations, models

PLUGIN_MODELS = (
    "card",
    "collapsible",
    "column",
    "divider",
    "flex",
    "hero",
    "responsiveimage",
    "responsiveimageoverlay",
    "row",
    "section",
    "slide",
    "slider",
)
APPLIES_TO = ("lower", "above", "only")


def to_list(stored):
    """Milton 0.2's ``{breakpoint: {name: value}}`` as the list of rules."""
    if isinstance(stored, list):
        return stored
    if not isinstance(stored, dict):
        return []
    return [
        {"breakpoint": name, "applies_to": "lower", "settings": values}
        for name, values in stored.items()
        if isinstance(values, dict) and values
    ]


def to_dict(rules, names=None):
    """
    Back again, for the rules a dict can hold: "and lower" ones, with only
    the settings in ``names`` if given.
    """
    if not isinstance(rules, list):
        return rules if isinstance(rules, dict) else {}
    stored = {}
    for rule in rules:
        if isinstance(rule, dict) and rule.get("applies_to", "lower") == "lower":
            settings = {
                name: value
                for name, value in (rule.get("settings") or {}).items()
                if names is None or name in names
            }
            if settings:
                stored.setdefault(rule.get("breakpoint"), {}).update(settings)
    return stored


def forwards(apps, schema_editor):
    for name in PLUGIN_MODELS:
        model = apps.get_model("milton", name)
        for plugin in model.objects.only("pk", "responsive").iterator():
            rules = to_list(plugin.responsive)
            if rules != plugin.responsive:
                model.objects.filter(pk=plugin.pk).update(responsive=rules)

    # A slider's rules were rows; they join its visibility rules in the list.
    Slider = apps.get_model("milton", "slider")
    SliderResponsiveRule = apps.get_model("milton", "sliderresponsiverule")
    rows = SliderResponsiveRule.objects.select_related("breakpoint").order_by(
        "slider_id", "-breakpoint__max_width", "applies_to"
    )
    by_slider = {}
    for row in rows:
        if isinstance(row.settings, dict) and row.settings:
            by_slider.setdefault(row.slider_id, []).append(row)
    for slider in Slider.objects.filter(pk__in=by_slider).only("pk", "responsive"):
        rules = to_list(slider.responsive)
        for row in by_slider[slider.pk]:
            applies_to = row.applies_to if row.applies_to in APPLIES_TO else "lower"
            existing = next(
                (
                    rule
                    for rule in rules
                    if rule.get("breakpoint") == row.breakpoint.name
                    and rule.get("applies_to") == applies_to
                ),
                None,
            )
            if existing is None:
                rules.append(
                    {
                        "breakpoint": row.breakpoint.name,
                        "applies_to": applies_to,
                        "settings": dict(row.settings),
                    }
                )
            else:
                existing["settings"] = {**row.settings, **existing["settings"]}
        Slider.objects.filter(pk=slider.pk).update(responsive=rules)


def backwards(apps, schema_editor):
    # Rules for "and above" and "only" are lost, and so are a slider's rules
    # other than its visibility: its table of rules comes back empty.
    for name in PLUGIN_MODELS:
        model = apps.get_model("milton", name)
        names = {"visibility"} if name == "slider" else None
        for plugin in model.objects.only("pk", "responsive").iterator():
            stored = to_dict(plugin.responsive, names)
            model.objects.filter(pk=plugin.pk).update(responsive=stored)


class Migration(migrations.Migration):

    dependencies = [
        ('milton', '0003_rename_picture_to_responsive_image'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
        migrations.RemoveConstraint(
            model_name='sliderresponsiverule',
            name='milton_slider_rule_unique',
        ),
        migrations.AlterField(
            model_name='card',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='collapsible',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='column',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='divider',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='flex',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='hero',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='responsiveimage',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='responsiveimageoverlay',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='row',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='section',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='slide',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.AlterField(
            model_name='slider',
            name='responsive',
            field=models.JSONField(blank=True, default=list, editable=False, verbose_name='Responsive rules'),
        ),
        migrations.DeleteModel(
            name='SliderResponsiveRule',
        ),
    ]
