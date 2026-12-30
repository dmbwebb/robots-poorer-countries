# Draw the essay's chart of US prices relative to Indian prices.
# Run from the top folder: Rscript 3_export_prices/5_essay_chart.R
suppressPackageStartupMessages(library(tidyverse))
source("shared/chart_theme.R")
results <- "3_export_prices/results"
groups <- c("Labour-intensive", "Capital-intensive", "Services")
panel <- c("Labour-intensive goods", "Capital-intensive goods", "Remote services")
cases <- c(today = "Today", frozen = "None", central = "Central", rapid = "Rapid")
positions <- c(0, 1.30, 2.35, 3.40)
prices <- read_csv(file.path(results, "price_ratios.csv"), show_col_types = FALSE) |>
  filter(rival == "US") |>
  pivot_longer(all_of(names(cases)), names_to = "scenario", values_to = "value") |>
  mutate(product = factor(panel[match(group, groups)], levels = panel),
         column = match(scenario, names(cases)), x = positions[column], case = cases[scenario],
         label = sprintf("%.2f×", floor(value * 100 + .5 + 1e-10) / 100))
stopifnot(nrow(prices) == 12, !anyNA(prices$value))

# The text under each panel must name exactly the goods that were priced.
goods <- read_csv(file.path(results, "prices_by_good.csv"), show_col_types = FALSE) |> distinct(group, product)
stopifnot(setequal(goods$product[goods$group == groups[1]],
                   c("Cotton dresses", "Cotton T-shirts", "Cotton towels",
                     "Leather boots", "Canvas handbags", "Steel brackets")),
          setequal(goods$product[goods$group == groups[2]],
                   c("Smartphones", "Paracetamol tablets", "Small cars", "Aluminium ingots",
                     "Insecticide", "Tractor tyres", "Ferro-alloys", "Gearboxes")))
items <- tibble(product = factor(panel, levels = panel), detail = c(
  "Cotton dresses, T-shirts,\ntowels, leather boots,\nhandbags and steel brackets",
  "Smartphones, paracetamol,\nsmall cars, aluminium,\ninsecticide, tractor tyres,\nferro-alloys and gearboxes",
  "Bookkeeping and customer\nsupport. The model assumes\nphysical robots have no direct\neffect on either service."))
periods <- tibble(x = c(positions[1], mean(positions[2:4])),
                  half_width = c(.43, diff(range(positions[2:4])) / 2 + .43),
                  text = c("2026", "Robotics progress, 2036"))
tone <- c(Today = "#C8D7D2", None = "#8BA7A3", Central = accent, Rapid = highlight)
top <- max(prices$value) + .44
chart <- ggplot(prices, aes(x = x, y = value)) +
  facet_wrap(vars(product), nrow = 1) +
  geom_hline(yintercept = seq_len(floor(top)), colour = rule, linewidth = .32, linetype = "22") +
  geom_hline(yintercept = 1, colour = "#78928C", linetype = "dashed", linewidth = .38) +
  geom_col(aes(fill = case), width = .76) +
  geom_hline(yintercept = 0, colour = muted, linewidth = .34) +
  borderless_label(aes(label = label), nudge_y = .205, colour = ink, fill = paper,
                   label.padding = unit(1.5, "pt"), family = family, fontface = "bold", size = 3.35) +
  geom_text(data = periods, aes(x = x, label = text), inherit.aes = FALSE, y = -.285,
            colour = ink, family = family, fontface = "bold", size = 3.02) +
  geom_segment(data = periods, aes(x = x - half_width, xend = x + half_width), inherit.aes = FALSE,
               y = -.51, yend = -.51, colour = "#95AEA8", linewidth = .36) +
  geom_text(aes(label = case), y = -.79, colour = muted, family = family, size = 3.12) +
  geom_segment(data = items, inherit.aes = FALSE, x = -.6, xend = 4, y = -1.085, yend = -1.085,
               colour = rule, linewidth = .35) +
  geom_text(data = items, aes(label = detail), inherit.aes = FALSE, x = 1.7, y = -1.27, vjust = 1,
            family = family, size = 3.25, lineheight = 1.13, colour = muted) +
  scale_fill_manual(values = tone) +
  scale_y_continuous(breaks = 0:floor(top), labels = function(y) paste0(y, "×")) +
  coord_cartesian(xlim = range(positions) + c(-.60, .60), ylim = c(-2.5, top), expand = FALSE, clip = "off") +
  labs(title = "US prices relative to Indian prices",
       subtitle = "Prices include delivery to Chicago and tariffs. At 1×, prices are equal.",
       caption = paste("Claude Opus 5.6 estimates. Both countries can adopt new robots. Rapid progress",
                       "assumes a $10,000 robot can do highly dexterous factory work by 2036.",
                       "Goods are among India’s largest exports, grouped using its factory survey.", sep = "\n"),
       y = "US price ÷ Indian price") +
  essay_theme() +
  theme(axis.title.y = element_text(family = family, size = 10.5, face = "bold", colour = ink, angle = 90,
                                    hjust = .85, margin = margin(r = 9)),
        strip.text = element_text(family = family, size = 11.2, face = "bold", colour = ink, margin = margin(b = 6)),
        axis.text.y = element_text(family = family, size = 10, colour = muted, margin = margin(r = 6)),
        panel.spacing.x = unit(13, "pt"))
ggsave("figures/export_prices.png", chart, width = 9, height = 6.4, dpi = 300, bg = paper, device = ragg::agg_png)
