A gallery to swipe through
==========================

Several images in a slider: three at a time on large screens, one on
phones.

.. figure:: ../images/slider/example.png
   :alt: A slider showing three images, with buttons and a pagination
   :width: 100%

Structure
---------

::

   Section
   └── Slider (3 per view, aspect ratio 4:3)
       ├── Slide (image)
       ├── Slide (image)
       ├── Slide (image)
       └── … one slide per image

Steps
-----

1. Add a **Section** and inside it a **Slider**:

   * Slides per view: **3**
   * Space between: **20**
   * Aspect ratio: **4:3**, so that all images have the same shape
   * Pagination: **One button per slide**

2. In the section **Responsive rules** at the bottom of the form, add a
   rule:

   * Breakpoint: the one for phones or tablets, such as **md**
   * Which screens: **and lower**
   * Settings: **Slides per view** at **1** and **Space between** at **0**

3. Save, then add a **Slide** inside the slider for each image and choose
   its image.

Result
------

Three images side by side that visitors move through with the buttons, the
pagination or by swiping. On small screens, one image at a time.

Variations
----------

* **One large image at a time:** set Slides per view to **1** and choose
  the effect **Fade**.
* **A slider that advances by itself:** set Autoplay to **Yes**.
* **Text on the images:** add text inside a slide. It is shown on top of
  the slide's image.
