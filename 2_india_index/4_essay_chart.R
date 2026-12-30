# Draw the essay's chart of how much work in India robots could do.
# Run from the top folder: Rscript 2_india_index/4_essay_chart.R
suppressPackageStartupMessages(library(tidyverse))
source("shared/chart_theme.R")
df <- read_csv("2_india_index/results/index.csv", show_col_types = FALSE) |>
  filter(str_detect(run, "used in the essay")) |>
  pivot_longer(ends_with("feasible_pct"), names_to = "measure", values_to = "hours") |>
  mutate(label = if_else(measure == "technically_feasible_pct", sprintf("%.0f%%", hours), sprintf("%.1f%%", hours)),
         measure = factor(measure, c("technically_feasible_pct", "economically_feasible_pct"),
                          c("Ignoring cost", "Only where robots would also cut costs")),
         year = factor(year, c(2036, 2026)))
stopifnot(nrow(df) == 4, !anyNA(df))
hour_breaks <- seq(0, 50, 10)
p <- ggplot(df, aes(hours, year, fill = year)) +
  geom_vline(xintercept = hour_breaks, colour = rule, linewidth = .33, linetype = "22") +
  geom_col(width = .61) +
  geom_text(aes(label = label), hjust = -.24, size = 4.95, family = family, colour = ink, fontface = "bold") +
  facet_wrap(~measure, ncol = 1) +
  scale_fill_manual(values = c("2026" = "#92BFB6", "2036" = accent)) +
  scale_x_continuous(breaks = hour_breaks, labels = function(x) paste0(x, "%"), expand = c(0, 0)) +
  coord_cartesian(xlim = c(0, max(df$hours) * 1.14), clip = "off") +
  labs(title = "What share of work in India could robots do?",
       x = "% of total hours worked today", y = NULL,
       caption = "Claude Opus 5.6 estimates using India’s 2025 Periodic Labour Force Survey.") +
  essay_theme(20.5) +
  theme(axis.title.x = element_text(colour = ink, size = 12.4, face = "bold", margin = margin(t = 8)),
        axis.text.x = element_text(colour = muted, size = 10.7, margin = margin(t = 7)),
        axis.text.y = element_text(size = 12.2, colour = ink, margin = margin(r = 11)),
        strip.text = element_text(hjust = 0, size = 13.2, face = "bold", colour = ink, margin = margin(t = 6, b = 5)),
        strip.clip = "off", strip.placement = "outside", panel.spacing.y = unit(12, "pt"))
ggsave("figures/india_robot_index.png",
       p, width = 8.7, height = 5.1, dpi = 300, bg = paper, device = ragg::agg_png)
