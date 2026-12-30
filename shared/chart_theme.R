# Colours, font and theme for the three essay charts. Run everything from the top folder of the repository.
# The two font files are fixed weights of Paper Mono, which is free to share under the licence in shared/fonts/OFL.txt.
family <- "Essay Paper Mono"
systemfonts::register_font(family, plain = "shared/fonts/PaperMono-440.ttf", bold = "shared/fonts/PaperMono-710.ttf")
ink <- "#1C302E"; accent <- "#006D66"; muted <- "#485C58"; rule <- "#CAD6CE"
paper <- "#FCFBF6"; highlight <- "#C74A25"
essay_theme <- function(title_size = 21) {
  theme_void(base_size = 12, base_family = family) +
    theme(plot.background = element_rect(fill = paper, colour = NA),
          plot.title.position = "plot", plot.caption.position = "plot",
          plot.title = element_text(colour = ink, face = "bold", size = title_size, margin = margin(b = 8)),
          plot.subtitle = element_text(colour = ink, size = 11.2, lineheight = 1.2, margin = margin(b = 12)),
          plot.caption = element_text(colour = muted, hjust = 0, size = 10.3, lineheight = 1.17, margin = margin(t = 15)),
          plot.margin = margin(16, 19, 14, 19), legend.position = "none")
}

# A text label with no border. ggplot2 4.0 renamed the option that sets the border width.
borderless_label <- function(...) {
  if (packageVersion("ggplot2") >= "4.0.0") geom_label(..., linewidth = 0) else geom_label(..., label.size = 0)
}
