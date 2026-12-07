# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.3.0] - 2026-12-07

### Added

- `manage.py milton_scss [path]` writes the site's breakpoints, grid columns
  and gaps as an SCSS module, with a `screens($name, $applies-to)` mixin for
  "and lower", "and above" and "only", so the project's own styles use the
  same screens as the editors' rules. `--check` fails while the file is out
  of date.

### Changed

- Responsive rules work the same way on every plugin, as the slider's did: a
  rule names a breakpoint, "and lower", "and above" or "only", and one or
  more settings. Where two rules change a setting on the same screen, the one
  for fewer screens counts. The last section of every plugin form,
  "Responsive rules", edits them with the new `<milton-responsive-rules>`
  element; the collapsible section per breakpoint is gone.
- `MiltonPlugin.responsive` is a list of rules,
  `[{"breakpoint": "md", "applies_to": "lower", "settings": {...}}]`. The
  migration `0004_responsive_rule_list` converts stored rules, and the
  dict of milton 0.2 is still read as "and lower".
- Milton writes the CSS of every rule into the page, scoped to the plugin,
  for the site's breakpoints as for the editors'. Rules are no longer
  rendered as classes (`row-md-columns-2`, `hidden-md`, `only-md`), and the
  project's media queries for them (`rules.scss`) can go.
- A slider's rules are stored with the others; the model
  `SliderResponsiveRule` and its table in the slider form are gone, and the
  migration moves its rows. The slider's visibility is one of its rule's
  settings.
- `RuleSetting` lives in `milton.responsive` and can have a `maximum`; the
  slider's settings are `milton.models.slider.SliderSetting`.

### Removed

- `MiltonPluginBase.get_rule_modifier`, `get_rule_classes` and
  `responsive_title`; `milton.forms.RuleSettingsField` and
  `RuleSettingsWidget`; `milton.models.slider.clean_rule_settings`. A plugin
  of its own now needs `responsive_fields` and `get_rule_styles` only, and
  may override `get_rule_settings`.

## [0.2.0] - 2026-12-06

### Added

- `PageContentModel`: placeholders for a page that is a Django view and not
  a CMS page, one object per page name and language, with the slots of
  `MILTON_PAGE_CONTENT_SLOTS`. `milton.pages.get_page_content()` gets it in
  a view, and `milton/cms_config.py` registers it with the CMS toolbar so
  editors fill it on the page itself. Its table is made by the migration
  `0002_pagecontentmodel`.

### Changed

- Plugin classes have no `Milton` prefix: `MiltonRowPlugin` is `RowPlugin`,
  and so on for all thirteen. Plugins stored under the old names need their
  `plugin_type` updated. The base classes `MiltonPlugin` and
  `MiltonPluginBase` keep their names.
- CSS classes have no `milton-` prefix and no `__` or `--`: `milton-row` is
  `row`, `milton-section__inner` is `section-inner`, `milton-row--gap-md` is
  `row-gap-md`, `milton-row--md-columns-2` is `row-md-columns-2`, and
  `milton-hidden--md` is `hidden-md`. The custom elements and the
  `--milton-*` custom properties are unchanged.
- The picture plugin is the responsive image plugin, in every name:
  `PicturePlugin` and `PictureOverlayPlugin` are `ResponsiveImagePlugin` and
  `ResponsiveImageOverlayPlugin`; the models `Picture` and `PictureOverlay`
  are `ResponsiveImage` and `ResponsiveImageOverlay`; the field
  `picture_type` is `responsive_image_type`; the classes `picture` and
  `picture-overlay` are `responsive-image` and `responsive-image-overlay`;
  the settings are `MILTON_RESPONSIVE_IMAGE_TYPES` and
  `MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES`; the templates are
  `milton/plugins/responsive_image.html` and `responsive_image_overlay.html`.
  The migration `0003_rename_picture_to_responsive_image` renames the
  tables. Editors see "Responsive image" and "Responsive image overlay".

## [0.1.0] - 2026-12-06

### Added

- Layout plugins: section, row, column and flex layout.
- Optional theme hooks for sections, rows, columns, heroes, cards, slides and
  picture overlays, offered in the plugin form only while the matching
  `MILTON_*_THEMES` setting lists themes.
- Picture plugin and the `{% milton_image %}` tag, with size sets from settings.
  Images are never enlarged, `srcset` includes candidates for high-density
  screens, `sizes` follows the screen width, and sizes that change the crop are
  rendered as the sources of a `<picture>`.
- Collapsible plugin with the `<milton-collapsible>` custom element.
- Divider, card and hero plugins.
- Picture overlay plugin, a child of the picture plugin.
- Slider and slide plugins with the `<milton-slider>` custom element, built on
  Swiper, with project-wide defaults in `MILTON_SLIDER_DEFAULTS` and layout
  rules per screen width.
- Responsive rules on every plugin: per breakpoint in `MILTON_BREAKPOINTS`,
  editors can set a plugin's layout fields again and hide or show it. Milton
  renders the rules as classes such as `milton-row--md-columns-2` and
  `milton-hidden--sm`; the media queries are left to the project.
- Structural CSS, built with Vite and SCSS; custom elements built with Aurelia 2.
- Documentation, built with Sphinx: developer documentation in `docs/`, and a
  guide for editors in `milton.editor_guide` that ships with the package.
  `copy_editor_guide()` copies it into a site's own Sphinx documentation.
- A generator for the editor guide's screenshots, `docs/screenshots/run.py`.
- Size sets can be added in the Django admin (`ImageSizeSet`, `ImageSize`), on
  top of those in `MILTON_SIZE_SETS`. Plugin forms offer both; the settings'
  own cannot be changed there.
- Breakpoints are rows of a `Breakpoint` model. Those of `MILTON_BREAKPOINTS`
  are synced into it by name, updated in place and never deleted, and are
  read-only in the Django admin; editors can add breakpoints of their own.
  The sync runs after `migrate`, on the first request of each process and
  whenever the breakpoints are read for a form.
- A size of a size set in the admin is for a breakpoint, chosen by name, "and
  lower" (the default), "and above" or "only". Sizes in `MILTON_SIZE_SETS`
  can have a `min_width` as well as, or instead of, a `max_width`. Where
  several sizes apply to a screen, the most specific one is used.
- A slider's responsive rules: a rule is for a breakpoint "and lower" (the
  default), "and above" or "only", and changes one or more settings, each
  with its value: slides per view and per group, space between, centred
  slides, the offsets, speed, loop, the buttons, the pagination and swiping.
  Where several rules change a setting on a screen, the most specific one
  counts. `Slider.slides_per_group` is new.
- The slider's form hides settings while the setting they depend on is off
  and shows them together when it is on: the section "Slides" while the
  effect is "Slide", the autoplay delay while autoplay is on.
  `milton.forms.show_when()` does this for any form field.
- `milton-admin.js` and `milton-admin.css` are loaded by the slider's form:
  the `<milton-rule-settings>` element and the script that hides fields.
- For responsive rules on breakpoints that editors added, milton writes the
  CSS into the page, because the project's CSS has no media queries for
  them. Plugins say what a rule does in `get_rule_styles`. Rules on the
  site's own breakpoints are rendered as classes only, as before.

### Changed

- `MILTON_BREAKPOINTS` is a dict of names and widths, such as
  `{"sm": 480, "md": 768}`, instead of a tuple of widths.
- A slider's rules and the sizes of a size set (`ImageSize`) point at a
  breakpoint with a foreign key instead of storing a width, so they follow
  when a breakpoint's width changes.
- `SliderBreakpoint` (`slider.breakpoints`) is replaced by
  `SliderResponsiveRule` (`slider.responsive_rules`). A setting that a
  narrower rule leaves out now comes from the next wider rule that applies,
  not from the slider.
- The slider's options for the script: `navigation` and `pagination` are
  booleans, and the kind of pagination is `paginationType`.
- `milton.js` shares Aurelia with `milton-admin.js` in `chunks/define-*.js`.
- The migrations are one `0001_initial` until the first release: there is no
  history to keep yet. A database made with an earlier development version
  has the same tables; it only needs its `django_migrations` rows for
  `milton` other than `0001_initial` removed.
- `get_breakpoints()` moved from `milton.conf` to `milton.breakpoints` and
  returns all breakpoints from the database; `get_site_breakpoints()` returns
  those of the setting.
