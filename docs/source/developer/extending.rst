Extending milton
================

How to change what milton's plugins render, and how to build plugins of your
own on the same base, so that they get labels, attributes, themes and
responsive rules like milton's.

.. contents:: On this page
   :local:
   :depth: 1


.. _extending-templates:

Templates of your own
---------------------

There are two ways to change a plugin's markup.

**Override the template.** Every plugin renders
``milton/plugins/<name>.html``. A template of the same path in the project
replaces it for the whole site.

**Add a template variant.** Sections, responsive images, heroes and cards take their
template from a ``MILTON_*_TYPES`` :ref:`setting <setting-types>`, so an
editor can choose between variants:

.. code-block:: python

   MILTON_CARD_TYPES = [
       ("default", _("Default"), "milton/plugins/card.html"),
       ("horizontal", _("Image beside the text"), "site/plugins/card_horizontal.html"),
   ]

A template receives:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Variable
     - Meaning
   * - ``instance``
     - The plugin's model instance.
       ``instance.child_plugin_instances`` are its children.
   * - ``attrs``
     - The root element's attributes as one safe string with a leading
       space: milton's classes, the scope class of the responsive rules
       and whatever the editor entered in the attributes field. Write
       ``<div{{ attrs }}>``.
   * - ``alt_text``, ``caption``, ``link_url``
     - For plugins with an image or a link: the values with their
       fallbacks applied.
   * - ``poster_url``
     - Hero: the address of the video poster.
   * - ``trigger_plugins``, ``content_plugins``
     - Collapsible: its children, divided into the trigger and the rest.
   * - ``options``, ``navigation``, ``pagination``
     - Slider: the options for the slider script, and whether the controls
       are rendered.
   * - ``size_set``, ``loading``
     - Slide: the slider's size set, and ``eager`` for the first slide.

A minimal card variant:

.. code-block:: django

   {% load cms_tags milton %}{% include "milton/includes/css.html" %}
   <article{{ attrs }}>
     {% if instance.image %}
       {% milton_image instance.image instance.size_set alt=alt_text css_class="card-image" %}
     {% endif %}
     <div class="card-content">
       {% for plugin in instance.child_plugin_instances %}{% render_plugin plugin %}{% endfor %}
     </div>
   </article>

Keep the include of ``milton/includes/css.html`` and, for elements that need
the script, ``milton/includes/js.html``: they are what loads milton's assets
on the page.


A plugin of your own
--------------------

Base the model on ``milton.models.base.MiltonPlugin`` and the plugin class on
``milton.cms_plugins.base.MiltonPluginBase``.

.. code-block:: python

   # models.py
   from django.db import models
   from django.utils.translation import gettext_lazy as _

   from milton.fields import SettingChoicesField
   from milton.models.base import Gap, MiltonPlugin


   class Teasers(MiltonPlugin):
       theme = SettingChoicesField(
           _("Theme"),
           setting="SITE_TEASERS_THEMES",
           include_blank=True,
       )
       per_row = models.PositiveSmallIntegerField(_("Teasers per row"), default=3)
       gap = models.CharField(
           _("Gap"), max_length=8, choices=Gap.choices, blank=True, default=""
       )

.. code-block:: python

   # cms_plugins.py
   from cms.plugin_pool import plugin_pool
   from django.utils.translation import gettext_lazy as _

   from milton.cms_plugins.base import ATTRIBUTES_FIELDSET, MiltonPluginBase

   from . import models


   @plugin_pool.register_plugin
   class TeasersPlugin(MiltonPluginBase):
       model = models.Teasers
       name = _("Teasers")
       module = _("Content")
       render_template = "site/plugins/teasers.html"
       allow_children = True
       block_class = "teasers"
       responsive_fields = ("per_row", "gap")

       fieldsets = [
           (None, {"fields": ("label", "theme", "per_row", "gap")}),
           ATTRIBUTES_FIELDSET,
       ]

       def get_modifiers(self, instance):
           modifiers = [f"per-row-{instance.per_row}"]
           if instance.theme:
               modifiers.append(f"theme-{instance.theme}")
           if instance.gap:
               modifiers.append(f"gap-{instance.gap}")
           return modifiers

.. code-block:: django

   {# site/plugins/teasers.html #}
   {% load cms_tags %}
   <div{{ attrs }}>
     {% for plugin in instance.child_plugin_instances %}{% render_plugin plugin %}{% endfor %}
   </div>

This plugin renders ``<div class="teasers teasers-per-row-3 …">``, has a
label and an attributes field, offers a theme while ``SITE_TEASERS_THEMES``
lists any, and has responsive rules for its two layout fields. What those
rules do in CSS it says in ``get_rule_styles``, see
:ref:`extending-responsive`.

What the base classes provide:

``MiltonPlugin``
   The fields ``label``, ``attributes`` and ``responsive``, a ``__str__``
   that falls back to the primary key, and ``get_responsive_rules()`` and
   ``has_responsive_rule(name)``. Override ``get_short_description()`` for
   what the structure board shows next to the plugin's name.

``MiltonPluginBase``
   ``block_class``
      The root element's class.

   ``get_modifiers(instance)``
      The modifier names. ``"gap-md"`` becomes ``<block_class>-gap-md``.
      Modifiers are slugified, because their values may come from settings.

   ``get_extra_attrs(context, instance)``
      Further attributes for the root element, as a dict. ``None``,
      ``False`` and empty strings are left out, ``True`` renders a boolean
      attribute, and underscores become hyphens
      (``aria_label`` → ``aria-label``).

   ``responsive_fields``, ``get_rule_settings()``, ``get_rule_styles(name, value)``
      See below.

   The ``render()`` method puts ``attrs`` into the context and the CSS of
   the responsive rules into the page. A subclass that overrides
   ``render()`` calls ``super().render()`` first. ``get_form()`` and
   ``get_fieldsets()`` add the field and the section of the responsive
   rules; overrides of them call ``super()`` as well.

Fieldsets to reuse, from ``milton.cms_plugins.base``:
``ATTRIBUTES_FIELDSET`` (a collapsed "Advanced settings" with the attributes
field), ``ADVANCED_FIELDSET`` (the same with ``tag_type``) and
``LINK_FIELDSET`` (``link`` and ``link_target``).


.. _extending-show-when:

Settings that depend on another
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A form can keep a field out of sight while the setting it depends on is
off, as the slider's form does with the autoplay delay:

.. code-block:: python

   from django import forms
   from milton.forms import ADMIN_MEDIA, show_when


   class TeasersForm(forms.ModelForm):
       def __init__(self, *args, **kwargs):
           super().__init__(*args, **kwargs)
           # While the "more" link is ticked, ask for its text.
           show_when(self.fields["more_text"], "show_more", ["on"])

       @property
       def media(self):
           return super().media + ADMIN_MEDIA

The values are those the browser submits for the other field: ``"on"`` for a
ticked checkbox and ``""`` for an unticked one, the value of a select's
option, ``"true"``, ``"false"`` and ``"unknown"`` for Django's yes/no/unknown
select. The admin script hides the field's row, and a fieldset whose rows
are all hidden, so that settings that belong together come and go as a
group. A hidden field is still submitted and keeps its value. Without the
script, every field is shown.


.. _extending-responsive:

Responsive rules for your plugin
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Two things give a plugin responsive rules for its own fields:

``responsive_fields``
   The model fields a rule may change. Three kinds of fields work: fields
   with ``choices``, yes/no fields and whole numbers. Anything else raises
   ``ImproperlyConfigured`` when the form is built.

``get_rule_styles(name, value)``
   What a value of one of those fields does in CSS, as declarations by
   selector suffix: ``""`` is the plugin's own element, ``" > *"`` its
   children. Return what the plugin's own modifier class for that value
   does, so that a rule does exactly what the field does.

.. code-block:: python

   from milton.responsive import GAPS

   PER_ROW = {1: "100%", 2: "50%", 3: "33.333%", 4: "25%"}


   class TeasersPlugin(MiltonPluginBase):
       ...
       responsive_fields = ("per_row", "gap")

       def get_rule_styles(self, name, value):
           if name == "per_row" and value in PER_ROW:
               return {" > *": f"flex-basis: {PER_ROW[value]}"}
           if name == "gap" and value in GAPS:
               return {"": f"gap: {GAPS[value]}"}
           return {}

Milton then

* adds the section "Responsive rules" to the plugin form, offering the
  fields and the visibility,
* checks the rules with the model's ``clean()``, on every stretch of
  screens with the values that count there, and
* writes the CSS of the rules into the page, scoped to the plugin, see
  :ref:`responsive-generated-css`. The project's CSS needs nothing for them.

The declarations are written into the page as they are. Build them from
values the method knows, as above, and never from the stored value itself.
A value the method returns nothing for does nothing. The visibility comes
with the base class and needs nothing here.

``milton.responsive`` has the values milton's own classes use: ``GAPS``,
``DISTRIBUTION`` (``justify-content``) and ``ALIGNMENT``.

**What the form offers** is ``get_rule_settings()``: a list of
``milton.responsive.RuleSetting``, one for each of the ``responsive_fields``
in that order, with the field's label and choices, and the visibility last.
Override it to change a setting, for example to give a number a range:

.. code-block:: python

   from dataclasses import replace


   def get_rule_settings(self):
       return [
           replace(setting, minimum=1, maximum=4) if setting.name == "per_row" else setting
           for setting in super().get_rule_settings()
       ]

A ``RuleSetting`` has a ``name`` (the key in a rule's settings), a
``label``, a ``kind`` (``"choice"``, ``"number"`` or ``"boolean"``),
``choices``, a ``unit`` shown after a number, and ``minimum`` and
``maximum``. The form checks values against it. A setting that is not one of
the ``responsive_fields`` gets no CSS from milton: the slider returns its
Swiper settings here and passes them to its script itself.


Fields and mixins to reuse
~~~~~~~~~~~~~~~~~~~~~~~~~~

From ``milton.fields``:

``SettingChoicesField(setting="…", include_blank=False)``
   A ``CharField`` whose options are read from a Django setting at runtime.
   Entries are ``(value, label)``, ``(value, label, template)`` or bare
   strings. It adds no database-level choices, so changing the setting never
   needs a migration. In forms it is a select, or a hidden input while there
   is nothing to choose: fewer than two options, or none at all with
   ``include_blank``. For template variants it adds
   ``get_<field>_template(default="")`` to the model.

``SizeSetField()``
   The name of a size set, from ``MILTON_SIZE_SETS`` or from the admin.
   In forms it is a select, hidden while there are no size sets.

``TagTypeField()``
   The HTML tag of an element, limited to ``MILTON_TAG_CHOICES``.

``AttributesField()``
   djangocms-attributes-field with milton's label and help text.

From ``milton.models.mixins``:

``ImageMixin``
   An optional filer ``image`` with ``alt_text``, and ``get_alt_text()``.

``CaptionMixin``
   A ``caption`` for the image, and ``get_caption()``, which falls back to
   the file's caption and author.

``LinkMixin``
   A djangocms-link ``link`` with ``link_target``, and ``get_link_url()``.

From ``milton.models.base``: the choices ``Justify``, ``Align`` and ``Gap``.

.. note::

   Put a mixin before ``MiltonPlugin`` in the list of bases, as milton's own
   models do: ``class Teaser(ImageMixin, LinkMixin, MiltonPlugin)``.


Rendering attributes yourself
-----------------------------

``milton.helpers.build_attrs`` is what builds ``attrs``. It is useful in a
plugin that is not based on ``MiltonPluginBase``, or for an inner element:

.. code-block:: python

   from milton.helpers import build_attrs

   build_attrs({"class": "wide", "data-id": "7"}, ["teaser", "teaser--dark"], id_="first")
   # ' class="teaser teaser--dark wide" data-id="7" id="first"'

An editor's ``class`` is merged with the plugin's classes instead of
producing a second ``class`` attribute.
