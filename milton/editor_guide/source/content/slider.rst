Slider
======

A slider shows slides that visitors swipe or click through. It consists of
two plugins: the **Slider**, which holds the settings, and one **Slide**
inside it for each slide.

.. figure:: ../images/slider/example.png
   :alt: A slider showing three slides, with buttons and a pagination
   :width: 100%

   A slider with three slides per view, navigation buttons and a
   pagination.


On the page
-----------

Visitors move through the slides by swiping, with the previous and next
buttons, with the pagination or with the arrow keys. A slider can also
advance by itself.


The form
--------

.. figure:: ../images/slider/form.png
   :alt: The form of the Slider plugin
   :width: 100%

Many fields can be left empty and then do what is usual for sliders on your
site. The form shows that value as *Default (…)*, or in grey inside the
field.

The form only shows what applies. Settings that depend on another setting
stay out of sight until that one is switched on, and then appear together:
the section *Slides* while the effect is *Slide*, the autoplay delay while
autoplay is on.

Label
   A name for the structure board, see :doc:`../basics`.

Effect
   *Slide* moves the slides sideways. *Fade* blends one into the next and
   always shows one slide at a time.

Speed
   How long the change from one slide to the next takes, in milliseconds.

Aspect ratio
   Gives every slide the same shape, written as width:height, such as
   ``16:9`` or ``4:3``. Images are cut to fit. Leave empty to let each
   slide be as tall as its content.

Slides
   Shown while the effect is *Slide*.

   Slides per view
      How many slides are visible at a time. With *Auto*, each slide keeps
      its own width.

   Slides per group
      How many slides move at a time. With three slides per view and three
      per group, a click on *next* brings three new slides.

   Space between
      The distance between slides, in pixels.

   Centered slides
      Places the current slide in the centre instead of at the start.

   Offset before and Offset after
      Empty space before the first and after the last slide, in pixels.

Autoplay
   Autoplay
      Advances by itself. Autoplay pauses while the mouse is over the
      slider, and is switched off for visitors who have asked their device
      to reduce motion.

   Autoplay delay
      Shown while autoplay is on. The time each slide stays, in
      milliseconds: 5000 is five seconds.

Controls
   Navigation
      Shows the previous and next buttons.

   Pagination
      *One button per slide*, or the current slide and the total, such as
      *2 / 5*. Leave empty for none.

   Keyboard
      Lets visitors change slides with the arrow keys.

   Loop
      Continues with the first slide after the last.

Advanced settings
   Size set for slide images
      The sizes the images of all slides are delivered in, see
      :doc:`responsive_image`.

   First slide
      The number of the slide shown first.

   Attributes
      See :doc:`../basics`.

Responsive rules
   What the slider does differently on some screens, see below.


Responsive rules
----------------

At the bottom of the form is the section **Responsive rules**, as in every
plugin's form. Each rule is an exception: on some screens, one or more
settings of the slider get another value. How rules work is explained in
:doc:`../responsive`.

.. figure:: ../images/slider/rules.png
   :alt: Two rules: md and lower with one slide per view and no space between, sm and lower without navigation
   :width: 100%

   One slide per view without space on screens up to 768 pixels, and no
   buttons on the narrowest screens.

A rule has three parts:

Breakpoint
   One of the :doc:`breakpoints <../breakpoints>`, chosen by its name.
   Behind the name are the screens the breakpoint stands for by itself:
   *md (481 to 768 px)*.

Which screens
   The choice beside the breakpoint, counted from it:

   .. list-table::
      :header-rows: 1
      :widths: 24 76

      * - Choice
        - With *md (481 to 768 px)*
      * - **and lower**
        - Screens of the breakpoint and all narrower ones: up to 768
          pixels.
      * - **and above**
        - Screens of the breakpoint and all wider ones: from 481 pixels.
      * - **only**
        - Screens of the breakpoint alone: 481 to 768 pixels.

Settings
   What is different on these screens: pick the setting and give it its
   value. **Add setting** adds another; the cross at the end of a setting
   removes it again. A rule needs at least one.

These settings can be changed by a rule:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Setting
     - Value
   * - Slides per view
     - *Auto* or a number.
   * - Slides per group
     - A number.
   * - Space between
     - Pixels.
   * - Centered slides
     - Yes or no.
   * - Offset before, Offset after
     - Pixels.
   * - Speed
     - Milliseconds.
   * - Loop
     - Yes or no.
   * - Navigation
     - Yes or no: whether the buttons are shown.
   * - Pagination
     - Yes or no: whether the pagination is shown. Its kind is the one
       chosen under *Controls*, or one button per slide if none is chosen
       there.
   * - Swiping
     - Yes or no: whether visitors can drag the slides with a finger or
       the mouse.
   * - Visibility
     - Hides the whole slider on these screens, or shows it only there,
       see :doc:`../responsive`.

The effect, autoplay, the keyboard and the aspect ratio are the same on all
screens. While the effect is *Fade*, a rule's settings from the section
*Slides* are not used.

A typical slider shows three slides per view on large screens and has one
rule: *md*, *and lower*, with the setting *Slides per view* at 1.

Where several rules change the same setting on a screen, the most exact one
counts: a rule for a breakpoint **only** first, then **and lower**, the
narrowest breakpoint first, then **and above**, the widest first. What a
rule does not set comes from the next rule that applies, and from the
slider's own settings after that.


Slide
-----

Add one slide inside the slider for each slide.

.. figure:: ../images/slider/slide_form.png
   :alt: The form of the Slide plugin
   :width: 100%

Image
   The slide's image. It is optional: a slide can also consist of content
   only.

Alternative text
   Describes the image for people who cannot see it. Leave empty to use the
   text stored with the image file.

Caption
   A text shown with the image. Leave empty to use the caption stored with
   the image file.

Theme
   The look of the slide's content. Only shown if your site offers themes
   for slides.

Link
   Folded away under *Link*. Makes the whole slide a link.

Advanced settings
   Label and Attributes, see :doc:`../basics`.

Plugins inside a slide are shown **on top of** its image: a heading, a
text, a button.


Tips
----

* Slides are shown in the order they have in the structure board. Drag them
  to change it.
* Set an aspect ratio when the slides' images have different shapes.
  Otherwise the slides are of different heights.
* Visitors rarely wait for a slider. Put what matters most on the first
  slide.
