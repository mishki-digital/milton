from django.forms.utils import flatatt


def join_classes(*classes):
    """Join CSS classes, dropping empty ones and duplicates, keeping order."""
    seen = []
    for entry in classes:
        for name in str(entry or "").split():
            if name not in seen:
                seen.append(name)
    return " ".join(seen)


def build_attrs(attributes=None, classes=(), **extra):
    """
    Render HTML attributes for a plugin's root element.

    ``attributes`` is the editor-supplied dict from an ``AttributesField``;
    its ``class`` is merged with milton's own ``classes`` instead of producing
    a second class attribute. ``extra`` adds attributes set by the plugin:
    ``None`` and ``False`` are left out, ``True`` renders a boolean attribute,
    and trailing underscores are stripped (``id_="x"``).

    Returns a safe string with a leading space, ready for ``<div{{ attrs }}>``.
    """
    attrs = dict(attributes or {})
    for key, value in extra.items():
        if value is None or value is False or value == "":
            continue
        attrs[key.rstrip("_").replace("_", "-")] = value
    css_class = join_classes(*classes, attrs.pop("class", ""))
    if css_class:
        attrs = {"class": css_class, **attrs}
    return flatatt(attrs)


def parse_aspect_ratio(value):
    """
    Read an aspect ratio written as ``16:9``, ``16/9`` or ``1.78``.

    Returns ``(width, height)`` as floats, or ``None`` for an empty or
    unreadable value.
    """
    text = str(value or "").strip()
    if not text:
        return None
    for separator in (":", "/"):
        if separator in text:
            parts = text.split(separator, 1)
            break
    else:
        parts = [text, "1"]
    try:
        width, height = (float(part) for part in parts)
    except ValueError:
        return None
    if width <= 0 or height <= 0:
        return None
    return width, height
