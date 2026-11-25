# MATH4105 Probability and Statistics: Computing notes

R programming notes for the computing component of MATH4105 Probability and Statistics, Lancaster University.
Adapted from the first five chapters of the MATH245 Computational Mathematics notes (<https://lumath245.github.io/>).

## Build and publish

```bash
quarto render                # builds the book into _book/
quarto publish gh-pages      # renders and pushes to the gh-pages branch
```

Each chapter is rendered in its own R session: objects a chapter needs from a previous week are recreated in its hidden setup chunk.
Rendering needs the `tidyverse` R packages.

## Figures

The diagrams are SVGs drawn by scripts; run them from this folder after editing them:

```bash
python3 scripts/make_diagrams.py          # the diagrams (flowcharts, map/reduce, ...)
python3 scripts/make_code_annotations.py  # the annotated code, images/chapterN/annot_*.svg
Rscript scripts/make_ggplot_figure.R      # the annotated ggplot of week 10
```

`make_code_annotations.py` holds its own copy of each code chunk: if you change a chunk in the notes, change it there too.
