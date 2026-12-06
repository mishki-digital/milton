from cms.plugin_pool import plugin_pool
from django import forms
from django.contrib import admin
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from .. import models
from ..breakpoints import BreakpointInlineMixin
from ..conf import get_slider_defaults
from ..forms import ADMIN_MEDIA, RuleSettingsField, show_when
from ..models.slider import RULE_SETTINGS, clean_rule_settings
from .base import LINK_FIELDSET, MiltonPluginBase

#: Fields that mean something only while slides move past each other: fading
#: shows one slide at a time.
LAYOUT_FIELDS = (
    "slides_per_view",
    "slides_per_group",
    "space_between",
    "centered_slides",
    "slides_offset_before",
    "slides_offset_after",
)


def default_label(value):
    return gettext("Default (%(value)s)") % {"value": value}


class SliderForm(forms.ModelForm):
    """
    Shows the project's defaults where a field may be left empty, and keeps
    settings out of sight while the setting they depend on is off.
    """

    class Meta:
        model = models.Slider
        fields = (
            "label",
            "effect",
            "speed",
            "aspect_ratio",
            *LAYOUT_FIELDS,
            "autoplay",
            "autoplay_delay",
            "navigation",
            "pagination",
            "loop",
            "keyboard",
            "initial_slide",
            "size_set",
            "attributes",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        defaults = get_slider_defaults()

        for name in ("centered_slides", "autoplay", "navigation"):
            current = gettext("Yes") if defaults[name] else gettext("No")
            self.fields[name].widget.choices = [
                ("unknown", default_label(current)),
                ("true", gettext("Yes")),
                ("false", gettext("No")),
            ]

        for name in ("slides_per_view", "effect"):
            field = self.fields[name]
            labels = dict(field.choices)
            current = labels.get(str(defaults[name]), defaults[name])
            field.choices = [
                (value, default_label(current) if value == "" else label)
                for value, label in field.choices
            ]

        for name in ("space_between", "speed"):
            self.fields[name].widget.attrs["placeholder"] = str(defaults[name])

        # An empty field follows the project's default, so the default
        # decides whether "empty" counts as on.
        sliding = [models.Slider.Effect.SLIDE.value]
        if defaults["effect"] == models.Slider.Effect.SLIDE:
            sliding.append("")
        for name in LAYOUT_FIELDS:
            show_when(self.fields[name], "effect", sliding)
        show_when(
            self.fields["autoplay_delay"],
            "autoplay",
            ["true", "unknown"] if defaults["autoplay"] else ["true"],
        )

    @property
    def media(self):
        return super().media + ADMIN_MEDIA


class SliderResponsiveRuleInline(BreakpointInlineMixin, admin.TabularInline):
    model = models.SliderResponsiveRule
    extra = 0
    fields = ("breakpoint", "applies_to", "settings")

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "settings":
            return db_field.formfield(
                form_class=RuleSettingsField,
                settings=RULE_SETTINGS,
                clean_settings=clean_rule_settings,
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)


@plugin_pool.register_plugin
class MiltonSliderPlugin(MiltonPluginBase):
    model = models.Slider
    form = SliderForm
    name = _("Slider")
    module = _("Content")
    render_template = "milton/plugins/slider.html"
    allow_children = True
    child_classes = ["MiltonSlidePlugin"]
    block_class = "milton-slider"
    inlines = [SliderResponsiveRuleInline]
    # "Responsive rules" is the table below the form here.
    responsive_title = _("Visibility")

    fieldsets = [
        (None, {"fields": ("label", "effect", "speed", "aspect_ratio")}),
        (
            # Shown while the effect is "Slide".
            _("Slides"),
            {
                "fields": (
                    ("slides_per_view", "slides_per_group"),
                    "space_between",
                    "centered_slides",
                    ("slides_offset_before", "slides_offset_after"),
                )
            },
        ),
        # The delay is shown while autoplay is on.
        (_("Autoplay"), {"fields": ("autoplay", "autoplay_delay")}),
        (_("Controls"), {"fields": ("navigation", "pagination", "keyboard", "loop")}),
        (
            _("Advanced settings"),
            {
                "classes": ("collapse",),
                "fields": ("size_set", "initial_slide", "attributes"),
            },
        ),
    ]

    def get_modifiers(self, instance):
        return ["aspect-ratio"] if instance.get_aspect_ratio() else []

    def get_extra_attrs(self, context, instance):
        return {
            "role": "region",
            "aria_roledescription": gettext("carousel"),
            "aria_label": gettext("Slider"),
        }

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        options = instance.get_options()
        slides = instance.child_plugin_instances or []
        context.update(
            {
                "options": options,
                # Rendered where any screen shows them; the slider script
                # hides them on the others.
                "navigation": "navigation" in options,
                "pagination": "pagination" in options,
                # Read by the slides rendered inside this slider.
                "milton_slider": instance,
                "milton_first_slide_pk": slides[0].pk if slides else None,
            }
        )
        return context


@plugin_pool.register_plugin
class MiltonSlidePlugin(MiltonPluginBase):
    model = models.Slide
    name = _("Slide")
    module = _("Content")
    render_template = "milton/plugins/slide.html"
    allow_children = True
    parent_classes = ["MiltonSliderPlugin"]
    block_class = "milton-slide"

    fieldsets = [
        (None, {"fields": ("image", "alt_text", "caption", "theme")}),
        LINK_FIELDSET,
        (
            _("Advanced settings"),
            {"classes": ("collapse",), "fields": ("label", "attributes")},
        ),
    ]

    def get_modifiers(self, instance):
        return [f"theme-{instance.theme}"] if instance.theme else []

    def get_css_classes(self, instance):
        # The class the slider script looks for.
        return [*super().get_css_classes(instance), "swiper-slide"]

    def get_slider(self, context, instance):
        slider = context.get("milton_slider")
        if isinstance(slider, models.Slider) and slider.pk == instance.parent_id:
            return slider
        # Rendered on its own, as django CMS does after an edit.
        parent = instance.parent.get_bound_plugin() if instance.parent_id else None
        return parent if isinstance(parent, models.Slider) else None

    def render(self, context, instance, placeholder):
        context = super().render(context, instance, placeholder)
        slider = self.get_slider(context, instance)
        is_first = context.get("milton_first_slide_pk") == instance.pk
        context.update(
            {
                "size_set": slider.get_slide_size_set() if slider else None,
                "loading": "eager" if is_first else "lazy",
                "alt_text": instance.get_alt_text(),
                "caption": instance.get_caption() if instance.image_id else "",
                "link_url": instance.get_link_url(),
            }
        )
        return context
