Questions and answers
=====================

A list of questions that open one at a time.

.. figure:: ../images/collapsible/example.png
   :alt: Three questions below each other, the second one open
   :width: 100%

Structure
---------

::

   Section
   ├── Collapsible (trigger text: first question, group: faq)
   │   └── Text
   ├── Collapsible (trigger text: second question, group: faq)
   │   └── Text
   └── Collapsible (trigger text: third question, group: faq)
       └── Text

Steps
-----

1. Add a **Section**.
2. Inside the section, add a **Collapsible**:

   * Trigger text: the question
   * Under *Advanced settings*, Group: **faq**

3. Inside the collapsible, add the answer.
4. Repeat for every question, with the **same group**.

Result
------

Visitors see the questions. Clicking one opens its answer and closes the
one that was open.

Variations
----------

* **Several answers open at once:** leave *Group* empty.
* **The first answer open from the start:** tick *Initially open* on the
  first collapsible.
* **Linking to one question:** give the collapsible an *Anchor*, such as
  ``delivery``. A link to the page ending in ``#delivery`` opens the page
  with that answer open.
* **Two lists on one page:** give each list its own group name.
