from django import template

from ..helpers import join_classes
from ..images import build_image

register = template.Library()


@register.inclusion_tag("milton/image.html")
def milton_image(image, size_set=None, alt=None, loading="lazy", css_class=""):
    """
    Render a filer image as a responsive ``<img>``.

        {% load milton %}
        {% milton_image article.image "teaser" %}
        {% milton_image article.image "hero" alt=article.title loading="eager" %}

    ``size_set`` is the name of an entry in ``MILTON_SIZE_SETS``; without it
    the image keeps its own proportions. ``alt`` defaults to the alternative
    text stored on the file.
    """
    if alt is None:
        alt = getattr(image, "default_alt_text", None) or ""
    return {
        "image": build_image(image, size_set),
        "alt": alt,
        "loading": loading,
        "css_class": join_classes("milton-image", css_class),
    }
