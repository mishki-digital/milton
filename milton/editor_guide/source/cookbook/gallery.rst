A gallery to swipe through
==========================

Several pictures in a slider: three at a time on large screens, one on
phones.

.. figure:: ../images/slider/example.png
   :alt: A slider showing three pictures, with buttons and a pagination
   :width: 100%

Structure
---------

::

   Section
   └── Slider (3 per view, aspect ratio 4:3)
       ├── Slide (image)
       ├── Slide (image)
       ├── Slide (image)
       └── … one slide per picture

Steps
-----

1. Add a **Section** and inside it a **Slider**:

   * Slides per view: **3**
   * Space between: **20**
   * Aspect ratio: **4:3**, so that all pictures have the same shape
   * Pagination: **One button per slide**

2. In the table **Responsive rules** at the bottom of the form, add a
   line:

   * Breakpoint: the one for phones or tablets, such as **md**
   * Applies to: **and lower**
   * Settings: **Slides per view** at **1** and **Space between** at **0**

3. Save, then add a **Slide** inside the slider for each picture and choose
   its image.

Result
------

Three pictures side by side that visitors move through with the buttons, the
pagination or by swiping. On small screens, one picture at a time.

Variations
----------

* **One large picture at a time:** set Slides per view to **1** and choose
  the effect **Fade**.
* **A slider that advances by itself:** set Autoplay to **Yes**.
* **Text on the pictures:** add text inside a slide. It is shown on top of
  the slide's image.
