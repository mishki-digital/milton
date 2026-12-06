# Minimal makefile for Sphinx documentation
#

# You can set these variables from the command line, and also
# from the environment for the first two.
SPHINXOPTS    ?=
SPHINXBUILD   ?= sphinx-build
SOURCEDIR     = source
BUILDDIR      = build

# Put it first so that "make" without argument is like "make help".
help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

.PHONY: help Makefile screenshots update-de html-de

# Regenerate the screenshots of the editor guide (needs Edge or Chrome).
screenshots:
	python screenshots/run.py

# Update the German .po files from the .pot files of "make gettext".
update-de:
	sphinx-intl update -p "$(BUILDDIR)/gettext" -l de -d "$(SOURCEDIR)/locale"

# Build the German HTML docs.
html-de:
	@$(SPHINXBUILD) -M html "$(SOURCEDIR)" "$(BUILDDIR)/de" -D language=de $(SPHINXOPTS) $(O)

# Catch-all target: route all unknown targets to Sphinx using the new
# "make mode" option.  $(O) is meant as a shortcut for $(SPHINXOPTS).
%: Makefile
	@$(SPHINXBUILD) -M $@ "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)
