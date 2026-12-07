from contextvars import ContextVar

from django.apps import apps
from django.contrib import admin
from django.utils.translation import gettext, ngettext
from django.utils.translation import gettext_lazy as _

from .breakpoints import BreakpointInlineMixin, sync_breakpoints
from .fields import SizeSetField
from .images import describe_dimensions, get_site_size_sets
from .models import Breakpoint, ImageSize, ImageSizeSet, PageContentModel
from .models.base import MiltonPlugin
from .responsive import parse_rules

# The uses of all breakpoints, while the list of breakpoints is made.
breakpoint_uses = ContextVar("milton_breakpoint_uses", default=None)


def describe_uses(count):
    if not count:
        return gettext("Not used")
    return ngettext("%(count)s plugin", "%(count)s plugins", count) % {"count": count}


def count_size_set_uses(name):
    """How many plugins, of any model with a ``SizeSetField``, use a size set."""
    uses = 0
    for model in apps.get_models():
        for field in model._meta.concrete_fields:
            if isinstance(field, SizeSetField) and field.model is model:
                uses += model._default_manager.filter(**{field.name: name}).count()
    return uses


def count_breakpoint_uses():
    """
    ``{breakpoint name: number of plugins with a rule for it}``. The rules
    are JSON lists, which not every database can search, so they are read.
    """
    uses = {}
    for model in apps.get_models():
        if issubclass(model, MiltonPlugin) and not model._meta.abstract:
            for stored in model._default_manager.values_list("responsive", flat=True).iterator():
                for name in {entry["breakpoint"] for entry in parse_rules(stored)}:
                    uses[name] = uses.get(name, 0) + 1
    return uses


class ImageSizeInline(BreakpointInlineMixin, admin.TabularInline):
    model = ImageSize
    extra = 0
    fields = ("breakpoint", "applies_to", "width", "height", "aspect_ratio")


@admin.register(ImageSizeSet)
class ImageSizeSetAdmin(admin.ModelAdmin):
    """
    The size sets editors add to those of ``MILTON_SIZE_SETS``.

    The site's own are listed above the table, but cannot be changed here.
    """

    list_display = ("label", "name", "description", "uses")
    search_fields = ("label", "name")
    inlines = [ImageSizeInline]
    fields = ("label", "name", "width", "height", "aspect_ratio")

    def get_readonly_fields(self, request, obj=None):
        # Plugins store the name, so it stays what it was when they did.
        return ("name",) if obj else ()

    def get_prepopulated_fields(self, request, obj=None):
        return {} if obj else {"name": ("label",)}

    @admin.display(description=_("Size"))
    def description(self, obj):
        return describe_dimensions(obj.width, obj.height, obj.get_aspect_ratio())

    @admin.display(description=_("Used by"))
    def uses(self, obj):
        return describe_uses(count_size_set_uses(obj.name))

    def changelist_view(self, request, extra_context=None):
        site_size_sets = [
            {
                "label": size_set.label,
                "name": size_set.name,
                "description": describe_dimensions(
                    size_set.width, size_set.height, size_set.aspect_ratio
                ),
            }
            for size_set in get_site_size_sets().values()
        ]
        return super().changelist_view(
            request, {**(extra_context or {}), "site_size_sets": site_size_sets}
        )


@admin.register(Breakpoint)
class BreakpointAdmin(admin.ModelAdmin):
    """
    All breakpoints: the site's own, from ``MILTON_BREAKPOINTS``, which can
    only be looked at here, and those editors add.
    """

    list_display = ("name", "width", "origin", "uses")
    search_fields = ("name",)
    fields = ("name", "max_width")

    def get_queryset(self, request):
        # The list and the form show the settings as they are now.
        sync_breakpoints()
        return super().get_queryset(request)

    def changelist_view(self, request, extra_context=None):
        # Counted once for the whole list.
        token = breakpoint_uses.set(count_breakpoint_uses())
        try:
            response = super().changelist_view(request, extra_context)
            if hasattr(response, "render"):
                response.render()
            return response
        finally:
            breakpoint_uses.reset(token)

    def get_readonly_fields(self, request, obj=None):
        # Plugins store their rules under the name.
        return ("name",) if obj else ()

    def has_change_permission(self, request, obj=None):
        if obj is not None and obj.from_settings:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.from_settings:
            return False
        return super().has_delete_permission(request, obj)

    @admin.display(description=_("Screens up to"), ordering="max_width")
    def width(self, obj):
        return gettext("%(width)s px") % {"width": obj.max_width}

    @admin.display(description=_("Belongs to"), ordering="from_settings")
    def origin(self, obj):
        return gettext("The site") if obj.from_settings else gettext("Editors")

    @admin.display(description=_("Used by"))
    def uses(self, obj):
        uses = breakpoint_uses.get()
        if uses is None:
            uses = count_breakpoint_uses()
        return describe_uses(uses.get(obj.name, 0))


@admin.register(PageContentModel)
class PageContentModelAdmin(admin.ModelAdmin):
    list_display = ("page_name", "language_code", "view_url_name")
    list_filter = ("language_code",)
    search_fields = ("page_name", "view_url_name")
