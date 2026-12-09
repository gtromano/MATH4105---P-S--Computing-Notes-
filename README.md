# MATH4105 Probability and Statistics: Computing notes

R programming notes for the computing component of MATH4105 Probability and Statistics, Lancaster University.
Adapted from the first five chapters of the MATH245 Computational Mathematics notes (<https://lumath245.github.io/>).

## Build and publish

```bash
quarto render                # builds the book into _book/, and updates _freeze/
```

The book is published on GitHub Pages by a GitHub Action, `.github/workflows/publish.yml`, at every push to `main`.
The Action does not run the R code: it reuses the results that `quarto render` stores in `_freeze/` (`freeze: auto` in `_quarto.yml`).
So, after changing a chapter, render it locally and commit `_freeze/` together with the `.qmd`.
If you push a changed chapter without its new frozen results, the Action tries to run R, which it does not have, and fails.

One-time setup on GitHub, before the first push: Settings → Pages → Build and deployment → Source: **GitHub Actions**.

Each chapter is rendered in its own R session: objects a chapter needs from a previous week are recreated in its hidden setup chunk.
Rendering needs the `tidyverse` R packages, and `spotify_sample.csv` in this folder for the target plot of Exercise 10.1.
The Spotify files are not in this repository, as they are not public: they are in the materials repository, and students download them from Moodle.

## Figures

The diagrams are SVGs drawn by scripts; run them from this folder after editing them:

```bash
python3 scripts/make_diagrams.py          # the diagrams (flowcharts, map/reduce, ...)
python3 scripts/make_code_annotations.py  # the annotated code, images/chapterN/annot_*.svg
Rscript scripts/make_ggplot_figure.R      # the annotated ggplot of week 10
```

`make_code_annotations.py` holds its own copy of each code chunk: if you change a chunk in the notes, change it there too.
