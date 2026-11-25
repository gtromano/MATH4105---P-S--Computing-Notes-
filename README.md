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
