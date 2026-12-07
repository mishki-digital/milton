API reference
=============

The parts of milton that are meant to be used from a project's own code.
:doc:`extending` shows them in context.


Settings
--------

.. automodule:: milton.conf
   :members: get_setting, get_slider_defaults


Breakpoints
-----------

.. autofunction:: milton.breakpoints.get_breakpoints

.. autofunction:: milton.breakpoints.get_site_breakpoints

.. autofunction:: milton.breakpoints.sync_breakpoints

.. autofunction:: milton.breakpoints.get_bands

.. autofunction:: milton.breakpoints.describe_band

.. autoclass:: milton.models.Breakpoint

.. autoclass:: milton.breakpoints.BreakpointInlineMixin

.. autoclass:: milton.models.breakpoints.ScreensMixin
   :members: get_screens

.. autofunction:: milton.breakpoints.screens_precedence


Plugin base classes
-------------------

.. autoclass:: milton.models.base.MiltonPlugin
   :members: get_responsive_rules, has_responsive_rule, get_short_description

.. autoclass:: milton.cms_plugins.base.MiltonPluginBase
   :members: get_modifiers, get_rule_modifier, get_rule_classes, get_rule_styles,
             get_generated_styles, get_extra_attrs, get_css_classes


Fields
------

.. autoclass:: milton.fields.SettingChoicesField
   :members: get_options, get_template

.. autoclass:: milton.fields.SizeSetField

.. autoclass:: milton.fields.TagTypeField

.. autoclass:: milton.fields.AttributesField


Model mixins
------------

.. autoclass:: milton.models.mixins.ImageMixin
   :members: get_alt_text

.. autoclass:: milton.models.mixins.CaptionMixin
   :members: get_caption

.. autoclass:: milton.models.mixins.LinkMixin
   :members: get_link_url


Images
------

.. autofunction:: milton.images.build_image

.. autoclass:: milton.images.RenderedImage
   :members: srcset

.. autoclass:: milton.images.Source
   :members: srcset

.. autoclass:: milton.images.Candidate

.. autoclass:: milton.images.SizeSet

.. autoclass:: milton.images.Size

.. autofunction:: milton.images.get_size_sets

.. autofunction:: milton.images.get_site_size_sets

.. autofunction:: milton.images.get_size_set

.. autoclass:: milton.models.ImageSizeSet
   :members: as_size_set

.. autoclass:: milton.models.ImageSize

.. autofunction:: milton.images.get_image_caption

.. autofunction:: milton.templatetags.milton.milton_image


Page content
------------

.. autoclass:: milton.models.PageContentModel
   :members: get_placeholder, get_placeholder_slots

.. autofunction:: milton.pages.get_page_content

.. autofunction:: milton.pages.render_page_content


Slider
------

.. autoclass:: milton.models.Slider
   :members: get_options, get_rule_base, get_steps, get_effective

.. autoclass:: milton.models.SliderResponsiveRule
   :members: get_settings

.. autoclass:: milton.models.slider.RuleSetting

.. autofunction:: milton.models.slider.clean_rule_settings

.. autofunction:: milton.models.slider.resolve_rules


Admin forms
-----------

.. automodule:: milton.forms
   :members: show_when, RuleSettingsWidget, RuleSettingsField


Responsive rules
----------------

.. automodule:: milton.responsive
   :members: build_form, build_fieldsets, build_form_field, rule_modifier,
             build_rule_styles, form_field_name, ResponsiveFormMixin


Helpers
-------

.. autofunction:: milton.helpers.build_attrs

.. autofunction:: milton.helpers.join_classes


Editor guide
------------

.. autofunction:: milton.editor_guide.copy_editor_guide
