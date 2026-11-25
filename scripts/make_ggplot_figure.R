# Annotated scatter plot for week 10 (the grammar of graphics: aesthetics and layers).
# Run from the root of the notes:  Rscript scripts/make_ggplot_figure.R
# Writes images/chapter5/ggplot.svg

library(ggplot2)

purple <- "#9933ff"
green <- "#00994d"
ink <- "#222222"

# arrows stop a little short of their target, so they do not cover the points
towards <- function(from_x, from_y, to_x, to_y, stop = 0.06) {
  data.frame(x = from_x, y = from_y,
             xend = to_x + stop * (from_x - to_x),
             yend = to_y + stop * (from_y - to_y))
}

# three of the cars, each one a point of the geom_point() layer
cars <- data.frame(hp = c(113, 91, 175), mpg = c(30.4, 26, 19.7))
# arrows start at the centre of their label, which is drawn on top of them
green_arrows <- towards(272, 22.5, cars$hp, cars$mpg)

purple_arrows <- rbind(
  towards(85, 13.8, 40, 21, stop = 0),   # to the y axis
  towards(300, 11.4, 190, 9.1, stop = 0) # to the x axis
)

arrow_spec <- arrow(length = unit(0.12, "inches"), type = "closed")

p <- ggplot(mtcars, aes(x = hp, y = mpg)) +
  geom_point(size = 2.2) +
  geom_segment(data = green_arrows, aes(x = x, y = y, xend = xend, yend = yend),
               colour = green, linewidth = 0.8, arrow = arrow_spec, inherit.aes = FALSE) +
  geom_segment(data = purple_arrows, aes(x = x, y = y, xend = xend, yend = yend),
               colour = purple, linewidth = 0.8, arrow = arrow_spec, inherit.aes = FALSE) +
  annotate("label", x = 272, y = 22.5,
           label = "each point is representing a car,\nand this is a layer conveyed\nto the geom_point()",
           border.colour = green, text.colour = ink, fill = "white",
           size = 4, linewidth = 0.8, label.padding = unit(0.5, "lines"), label.r = unit(0, "lines")) +
  annotate("label", x = 85, y = 13.8,
           label = "mpg will be translated by\nthe position on the y axis",
           border.colour = purple, text.colour = ink, fill = "white",
           size = 4, linewidth = 0.8, label.padding = unit(0.5, "lines"), label.r = unit(0, "lines")) +
  annotate("label", x = 300, y = 11.4,
           label = "hp will be translated by\nthe position on the x axis",
           border.colour = purple, text.colour = ink, fill = "white",
           size = 4, linewidth = 0.8, label.padding = unit(0.5, "lines"), label.r = unit(0, "lines")) +
  coord_cartesian(clip = "off") +
  theme_minimal(base_size = 14)

svg("images/chapter5/ggplot.svg", width = 8.75, height = 5.4)
print(p)
invisible(dev.off())
