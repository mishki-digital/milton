# milton

[![Version 0.3.0](https://img.shields.io/badge/version-0.3.0-blue)](CHANGELOG.md)

Structural plugins for django CMS: layout, responsive images, cards, heroes,
sliders and collapsibles, with responsive rules on every plugin.

Milton ships **no visual design**. Its CSS and JavaScript only cover mechanics:
how a row divides into columns, how an image scales, how a collapsible opens,
how a slider moves.
Colours, type, spacing values and themes belong to the project.

## Documentation

The documentation is in `docs/` and has two parts:

- **Developer documentation** (`docs/source/developer`): installation,
  settings, the markup and classes of every plugin, responsive rules, images,
  styling, extending and the API.
- **Editor guide** (`milton/editor_guide/source`): what each plugin does and
  how to fill in its form, with pictures and recipes, written for the people
  who edit pages. It is part of the installed package, so a site can include
  it in its own Sphinx documentation with two lines in `conf.py`:

  ```python
  from milton.editor_guide import copy_editor_guide

  copy_editor_guide(Path(__file__).parent / "plugins")  # then list plugins/index in a toctree
  ```

Build both with `uv pip install --group docs`, then `make html` in `docs/`
(`make.bat html` on Windows). This README is a short reference; the
documentation goes further.

## Requirements

- Python 3.10+
- Django 5.2+
- django CMS 5.0 or 5.1
- django-filer, easy-thumbnails, djangocms-link, djangocms-attributes-field
  (installed with milton)

## Installation

Milton is not on PyPI yet. Install it from its git repository, pinned to the
tag of a version. The current version is 0.3.0, tagged `v0.3.0`.

In a `requirements.txt`:

```
milton @ git+https://github.com/mishki-digital/milton.git@v0.3.0
```

In the `pyproject.toml` of a project managed with uv:

```toml
[project]
dependencies = [
    "milton==0.3.0",
]

[tool.uv.sources]
milton = { git = "https://github.com/mishki-digital/milton.git", tag = "v0.3.0" }
```

`uv add git+https://github.com/mishki-digital/milton.git --tag v0.3.0` writes
the same entry under `[tool.uv.sources]`.

Over SSH the address is
`git+ssh://git@github.com/mishki-digital/milton.git@v0.3.0` in a
`requirements.txt` and `git = "ssh://git@github.com/mishki-digital/milton.git"`
for uv.

The tag is what pins the version: pip and uv install what the tag points at
and do not compare it with a version number; `milton==0.3.0` states it for
the reader. To pin a single commit instead,
put its hash in place of the tag in a `requirements.txt`, and write
`rev = "<hash>"` in place of `tag` for uv.

Then add milton and the apps it builds on to the settings:

```python
INSTALLED_APPS = [
    # ...
    "cms",
    "menus",
    "treebeard",
    "sekizai",
    "filer",
    "easy_thumbnails",
    "djangocms_link",
    "djangocms_attributes_field",
    "milton",
]
```

```
python manage.py migrate milton
```

To crop images around the subject location set on a filer image, use filer's
thumbnail processor:

```python
THUMBNAIL_PROCESSORS = (
    "easy_thumbnails.processors.colorspace",
    "easy_thumbnails.processors.autocrop",
    "filer.thumbnail_processors.scale_and_crop_with_subject_location",
    "easy_thumbnails.processors.filters",
)
```

Milton's templates add its stylesheet and script to the sekizai `css` and `js`
blocks, so base templates need `{% render_block "css" %}` and
`{% render_block "js" %}`, as django CMS already requires.

## Plugins

| Plugin | Class | What it does |
|---|---|---|
| Section | `SectionPlugin` | Full-width band with a background layer and a width-limited inner container. Template variants and theme hooks come from settings. Can be hidden. |
| Row | `RowPlugin` | Grid. Equal columns by default, or a fixed column count. Gap, alignment, reverse order, optional stacking on small screens. Optional theme hook. |
| Column | `ColumnPlugin` | Child of a row, with a width (span) and offset in grid columns. Optional theme hook. |
| Flex layout | `FlexPlugin` | Free-form flex container: direction, distribution, alignment, gap, wrapping. |
| Divider | `DividerPlugin` | An `<hr>` between blocks of content. |
| Responsive image | `ResponsiveImagePlugin` | Responsive image from a filer image with `srcset`, `sizes`, intrinsic size and lazy loading; a `<picture>` where the crop differs per screen width. Optional link and caption. |
| Responsive image overlay | `ResponsiveImageOverlayPlugin` | Child of a responsive image: content placed over the image in one of nine positions. Optional theme hook. |
| Card | `CardPlugin` | Optional image, date and link around content from child plugins. Template variants and theme hook from settings. |
| Hero | `HeroPlugin` | Background image and/or looping video behind content from child plugins. Optional full window height and link. Template variants and theme hook from settings. |
| Slider | `SliderPlugin` | Slides per view, spacing, effect, autoplay, navigation, pagination, fixed aspect ratio, and exceptions per screen width. |
| Slide | `SlidePlugin` | Child of a slider: optional image behind content from child plugins. Optional link and theme hook. |
| Collapsible | `CollapsiblePlugin` | Content that opens and closes. Groups act as accordions; an anchor makes it linkable. |
| Collapsible trigger | `CollapsibleTriggerPlugin` | Optional child holding plugins that form the trigger, in place of plain trigger text. |

Every plugin has a label (shown only in the structure board), an attributes
field for extra HTML attributes such as a class, and
[responsive rules](#responsive-rules).

Cards, heroes, slides and overlays have no text field of their own: their
content is whatever plugins are placed inside them.

Plugin class names are plain: `RowPlugin`, `ColumnPlugin`, `CardPlugin`. django
CMS keeps one plugin per class name, so milton cannot be installed next to
another app that registers a plugin class of the same name.

## Settings

All settings are optional.

```python
# Tracks in the layout grid: the maximum for a row's column count and a
# column's width. The shipped CSS supports up to 12.
MILTON_GRID_COLUMNS = 12

# HTML tags editors may choose for layout plugins. The first is the default.
MILTON_TAG_CHOICES = ("div", "section", "article", "header", "footer", "aside")

# Template variants: (value, label, template). The field is hidden in the
# plugin form while there are fewer than two entries.
MILTON_SECTION_TYPES = [
    ("default", _("Default"), "milton/plugins/section.html"),
    ("narrow", _("Narrow"), "myproject/section_narrow.html"),
]
MILTON_RESPONSIVE_IMAGE_TYPES = [("default", _("Default"), "milton/plugins/responsive_image.html")]
MILTON_HERO_TYPES = [("default", _("Default"), "milton/plugins/hero.html")]
MILTON_CARD_TYPES = [("default", _("Default"), "milton/plugins/card.html")]

# Theme hooks: (value, label). Milton renders a class such as
# section-theme-<value> and nothing else; the project styles it.
# A plugin's form only has a theme field while its list is not empty.
MILTON_SECTION_THEMES = [("dark", _("Dark"))]
MILTON_ROW_THEMES = []
MILTON_COLUMN_THEMES = []
MILTON_HERO_THEMES = []
MILTON_CARD_THEMES = []
MILTON_SLIDE_THEMES = []
MILTON_RESPONSIVE_IMAGE_OVERLAY_THEMES = []

# What a slider does where an editor leaves a field empty; the slider form
# shows these as "Default (...)". Give any subset of the keys.
MILTON_SLIDER_DEFAULTS = {
    "slides_per_view": "1",  # "auto" or "1" to "6"
    "space_between": 0,  # px
    "speed": 300,  # ms
    "effect": "slide",  # or "fade"
    "centered_slides": False,
    "autoplay": False,
    "navigation": True,
}

# The site's own breakpoints: named screen widths in pixels; each name stands
# for "screens up to this width". They are synced into the database, where
# editors can add more (see "Breakpoints"). Responsive rules are for the
# screens of a breakpoint. The widths here are also the srcset candidates of
# images whose size set lists none.
MILTON_BREAKPOINTS = {"sm": 480, "md": 768, "lg": 1024, "xl": 1440}

# Named crops and sizes for images: see "Images".
MILTON_SIZE_SETS = {
    "teaser": {
        "label": _("Teaser"),
        "width": 800,  # the widest the image is shown, in px
        "aspect_ratio": 1.5,  # width / height
        "sizes": [  # optional: what differs up to max_width, from min_width, or between
            {"max_width": 480, "width": 440},
            {"max_width": 1024, "width": 640, "aspect_ratio": 1},
        ],
    },
}

# The placeholder slots of a page that is a Django view: see "Content on
# pages that are views".
MILTON_PAGE_CONTENT_SLOTS = ("header_content", "additional_content")
```

Changing any of these never requires a migration. `manage.py check` reports
malformed values.

## Responsive rules

An editor sets a plugin up for large screens and adds exceptions for some
screens. The last section of every plugin form, "Responsive rules", is a list
of rules. Each rule names a breakpoint, which of its screens it is for, and
one or more settings with another value:

- **and lower**: the screens of the breakpoint and all narrower ones,
- **and above**: its own screens and all wider ones,
- **only**: its own screens alone. With the default breakpoints, `md` stands
  for 481 to 768 px.

Where two rules change the same setting on a screen, the one for fewer
screens counts: "md only" beats "lg and lower", which beats "md and above".

| Plugin | Settings a rule can change |
|---|---|
| Row | Number of columns, gap, justify, align, reverse order |
| Column | Width, offset, justify, align |
| Flex layout | Direction, gap, justify, align, wrap |
| Hero | Full height |
| Responsive image overlay | Position |
| Slider | Slides per view and per group, space between, centered, offsets, speed, loop, navigation, pagination, swiping |
| Every plugin | Visibility: hide on these screens, or show only on these screens |

**The project's CSS needs nothing for the rules.** Milton works out which
value applies on which screens and writes the CSS into the page's `css` block,
scoped to the plugin:

```html
<!-- A row of 4 columns with the rule "lg and lower: Number of columns 2" -->
<style>@media (width <= 1024px){.rules-f27a839c.row{grid-auto-flow: row; grid-template-columns: repeat(2, minmax(0, 1fr))}}</style>
…
<div class="row row-columns-4 row-keep-columns rules-f27a839c">
```

A slider's rules are passed to the slider script instead, as Swiper's
breakpoints; only its visibility is CSS.

Rules are stored as a JSON list on the plugin:

```python
row.responsive
# [{"breakpoint": "lg", "applies_to": "lower", "settings": {"columns": 2}},
#  {"breakpoint": "sm", "applies_to": "only", "settings": {"visibility": "hidden"}}]
```

Things to know:

- A row with a rule for its number of columns no longer stacks below 640px by
  itself (see [Styling](#styling)); the rules say what happens there.
- Rules are checked like the plugin's own values, on every stretch of screens,
  so a rule cannot ask for more columns than the grid has.
- Rules stored for a breakpoint that no longer exists are ignored, and
  dropped when the plugin is next saved.
- Plugin forms have no responsive rules while there are no breakpoints at all.

A plugin of your own gets rules the same way: base its model on
`milton.models.base.MiltonPlugin` and its plugin class on
`milton.cms_plugins.base.MiltonPluginBase`, name the model fields a rule may
change in the plugin class's `responsive_fields`, and say what a value does in
CSS in `get_rule_styles(name, value)`. Fields with choices, yes/no fields and
whole numbers work.

### The breakpoints in the project's SCSS

The site's own styles can use the same breakpoints, and the same screens, as
the editors' rules. `manage.py milton_scss` writes them as an SCSS module:

```
python manage.py milton_scss web/static/styles/_milton.scss
python manage.py milton_scss --check web/static/styles/_milton.scss  # in CI
```

```scss
@use "sass:map";
@use "milton";

.teaser {
  @include milton.screens("md") { flex-direction: column; }  // md and lower
  @include milton.screens("xl", above) { gap: map.get(milton.$gaps, "lg"); }
}
```

The module has `$breakpoints`, `$narrower` (where each breakpoint's own
screens begin), `$grid-columns`, `$gaps` and the `screens($name,
$applies-to)` mixin. Run the command again after changing
`MILTON_BREAKPOINTS`; `--check` fails while the file is out of date.

### Breakpoints

`MILTON_BREAKPOINTS` holds the site's own breakpoints (`milton_scss` brings
them into the project's SCSS). Milton keeps every breakpoint as a row of
`milton.models.Breakpoint` and syncs the rows of the site's own with the
setting: after `migrate`, on the first request of every process, and whenever
a form or the admin reads them.

- The sync finds a row by name and updates it in place. It never deletes a
  row, so the sizes of size sets, which point at a breakpoint with a foreign
  key, and responsive rules, which are stored under its name, are never cut
  loose.
- In the Django admin under "Breakpoints", the site's own can be looked at but
  not changed or deleted. Editors can add breakpoints of their own, which the
  sync never touches.
- A breakpoint that is removed from the setting stays as a row and becomes the
  editors'.
- An editors' breakpoint works at once, everywhere, because milton writes
  the CSS of every rule into the page. Only the SCSS module of `milton_scss`
  does not know it: it has the site's own breakpoints.

## Images

Responsive images, cards, heroes and slides render their image through a size set, or
as uploaded when none is chosen. A size set gives the width the image is shown
at and, optionally, its crop; `sizes` lists what differs on screens up to a
`max_width`, from a `min_width`, or between the two. In the admin, a size is
for a breakpoint chosen by name, "and lower" (the default), "and above" or
"only".

`MILTON_SIZE_SETS` holds the site's own size sets. Editors can add more in the
Django admin under "Size sets", and plugin forms offer both. Plugins store a
size set's name, and a name in the settings wins over the same name in the
admin.

- **Never enlarged.** A size larger than the file is scaled down to what the
  file has, keeping the wanted proportions.
- **High-density screens.** `srcset` offers each width once and twice as
  large, as far as the file allows. Without `sizes`, the widths in
  `MILTON_BREAKPOINTS` are offered the same way.
- **`sizes` follows the screen.** The image is taken to be as wide as the
  screen, up to its own width. An image that is shown smaller than that, say
  in a narrow column, should get a size set with that width, or browsers
  download more than they need.
- **Other crops per screen width.** When a size changes the proportions, as
  the 1024px size above does, the image is rendered as a `<picture>` with a
  `<source media>` per size. A plain `srcset` cannot do this, because browsers
  pick from it by resolution and not by screen width. The `<picture>` has the
  class `image-set` and no box of its own (`display: contents`), so
  the `<img>` is styled the same either way.

In your own templates:

```django
{% load milton %}
{% milton_image article.image "teaser" %}
{% milton_image article.image "hero" alt=article.title loading="eager" %}
```

## Content on pages that are views

A list of articles or a search page is a Django view, not a CMS page, and
editors still want plugins on it. `PageContentModel` holds placeholders for
such a page, one object per page name and language:

```python
from milton.pages import get_page_content


def article_list(request):
    page_content = get_page_content(request, "articles", "articles:list")
    return render(request, "articles/list.html", {"page_content": page_content})
```

```django
{% load cms_tags %}
{% render_placeholder page_content.header_content %}
…
{% render_placeholder page_content.additional_content %}
```

The model is registered with the CMS toolbar, so the page gets the edit
button and editors add plugins on the page itself. The third argument is the
URL name of the view, which django CMS shows in edit mode; it must reverse
without arguments. Without it the placeholders are edited on a bare page,
`milton/pages/page_content.html`.

## Styling

Milton's markup uses plain class names with single hyphens: a plugin's own
class (`row`), its parts (`section-inner`) and its options (`row-gap-md`).
Only the custom elements (`<milton-slider>`, `<milton-collapsible>`) and the
custom properties (`--milton-gap`) carry milton's name.

These custom properties tune the structural CSS. Set them on `:root` or any
ancestor:

| Property | Purpose | Fallback |
|---|---|---|
| `--milton-gap` | Default gap of rows and flex layouts | `1rem` |
| `--milton-gap-sm`, `-md`, `-lg`, `-xl` | The gap sizes editors can pick | `0.5rem`, `1rem`, `2rem`, `4rem` |
| `--milton-section-padding` | Vertical padding of sections | `0` |
| `--milton-container-max-width` | Width limit of a section's content | none |
| `--milton-container-padding` | Side padding of a section's content | `0` |
| `--milton-hero-min-height` | Least height of a hero | `0` |
| `--milton-collapsible-duration` | Length of the open/close transition | `300ms` |
| `--milton-collapsible-easing` | Its timing function | `ease` |

Rows stack into one column below 640px, unless "Keep columns on mobile" is
ticked or the row has a responsive rule for its number of columns. This is
the only media query milton ships. That width and the number of column
classes are fixed when the CSS is compiled; to change them, compile
`frontend/src/styles` yourself with different `$stack-below` or `$grid-columns`.

A collapsible is a custom element with a shadow root. Style the trigger and
content you put inside it as usual, or reach its own parts with
`milton-collapsible::part(trigger)` and `::part(content)`. It fires a
`milton:toggle` event with `event.detail.open`.

### Slider

A slider is a `<milton-slider>` element around a [Swiper](https://swiperjs.com)
instance. Milton ships Swiper's structural CSS only, so the controls are plain
elements for the project to style:

| Selector | What it is |
|---|---|
| `.slider-button-prev`, `-next` | The navigation buttons, with the text "Previous" and "Next" |
| `.slider-button-disabled` | A button at the first or last slide |
| `.slider-button-locked` | Both buttons when all slides fit and there is nothing to slide |
| `.slider-pagination` | The pagination container |
| `.slider-bullet`, `-active` | One numbered button per slide position |
| `.slide`, `-media`, `-image`, `-caption`, `-content` | A slide and its parts; the content lies over the image |

Editors set a slider up for large screens and add responsive rules for some
screens, where slides per view, spacing and offsets may differ. Autoplay pauses
while the pointer is over the slider and is off for visitors who prefer
reduced motion. Without JavaScript the slides can be scrolled sideways.

The element fires `milton:slide-change` with `event.detail.index`. The Swiper
instance is available as `element.querySelector(".swiper").swiper`. Swiper is
loaded as a separate file, and only on pages that have a slider.

To bundle milton's CSS and script yourself instead of loading the shipped
files, override `milton/includes/css.html` and `milton/includes/js.html` with
empty templates.

## Development

```
uv venv
uv pip install -e . --group dev
pytest
ruff check . && ruff format --check .
```

The test settings double as a demo project:

```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Documentation and screenshots

```
uv pip install --group docs
cd docs
make html            # docs/build/html
make screenshots     # regenerate the editor guide's pictures
```

The pictures in the editor guide are generated: `docs/screenshots/run.py`
builds pages of plugins in a temporary database and photographs the plugin
forms and the rendered pages with Edge or Chrome. Run it after changing a form
or a template. Pages of the editor guide are edited in
`milton/editor_guide/source`; `docs/source/editor` is a copy made on every
build.

### Frontend

The frontend lives in `frontend/` and is built with Vite, SCSS and Aurelia 2
into `milton/static/milton/`. The built files are committed, so installing
milton never needs Node.

```
cd frontend
npm install
npm run dev      # playground at index.html with the plugins' markup
npm run build    # type-check, then write milton/static/milton/
```

Two bundles are built: `milton.js` and `milton.css` for the public site (plus
`chunks/swiper-*.js`, which `milton.js` loads when a page has a slider), and
`milton-admin.js` and `milton-admin.css` for the admin forms: the element
that edits a plugin's responsive rules, and the script that hides settings
while the setting they depend on is off.

Aurelia components are registered as native custom elements
(`frontend/src/shared/define.ts`). The browser upgrades them wherever they
appear, including content django CMS inserts after an edit, and the content
inside an element is never compiled by Aurelia.

## License

MIT
