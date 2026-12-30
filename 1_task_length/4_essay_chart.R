# Draw the essay's chart of how far robots get through tasks, with task length in the time a person would need by hand.
# The bar on the latest model spans all eight ways of converting remote-control time in 3_convert.R.
# Then print the projections to 2030 and 2036.
# Run from the top folder, after 3_convert.R: Rscript 1_task_length/4_essay_chart.R
suppressPackageStartupMessages({library(dplyr); library(ggplot2); library(jsonlite)})
source("shared/chart_theme.R")
s <- fromJSON("1_task_length/results/summary.json")
tab <- read.csv("1_task_length/results/by_task.csv")
main <- read.csv("1_task_length/data/pi_model_horizons.csv") %>% filter(in_pi_trend_line) %>% mutate(date = as.Date(date))
stopifnot(nrow(main) == 5)

# Every conversion is a line on log scales, so its slope and its value at 6 min 53 s give the value at any other length.
hand_seconds <- function(remote_seconds) {
  s$scenarios$at * (remote_seconds / s$horizon_teleop_seconds)^s$scenarios$slope
}
conv <- sapply(main$seconds, hand_seconds)
main <- main %>% mutate(hand = conv[s$scenarios$scenario == "main", ], lo = apply(conv, 2, min), hi = apply(conv, 2, max))
print(select(main, model, seconds, hand, lo, hi))

# Illustrative tasks use the two models' estimates directly, independent
# of the fit that converts each robot's measured time horizon.
examples <- c("toothpaste" = "Put away toothpaste", "sweater" = "Hang up a sweater",
              "student-desk" = "Tidy a student’s desk", "kitchen-tools" = "Sort kitchen utensils",
              "file-putaway" = "Put away a file", "packing-table" = "Tidy a packing table",
              "back-counter-closing" = "Clean up a café counter")
tasks <- tab %>% filter(id %in% names(examples)) %>%
  transmute(task = unname(examples[id]), y = est_main, seconds = paste0(round(y), "s"))
stopifnot(nrow(tasks) == length(examples))
main <- arrange(main, date) %>%
  mutate(x = as.numeric(date - min(date)),
         lab = paste0(ifelse(hand < 10, sprintf("%.1f", hand), round(hand)), "s"))
write_label <- function(x, y, label, size = 3.7, colour = ink, hjust = 0, face = "plain")
  annotate("text", x = x, y = y, label = label, size = size, family = family,
           fontface = face, colour = colour, hjust = hjust, lineheight = 1.12)
fits <- fromJSON("1_task_length/data/pi_progress_curves.json")
slopes <- fits$slope[match(main$model, fits$model)]
stopifnot(all(is.finite(slopes)), all(slopes > 0))
# PI's paper (p. 8) gives 8–30 seconds by teleoperation for its shortest
# quartile. Classify estimates in those units before converting to human time.
shortest <- 8
main$t80 <- main$seconds * 4^(-1 / slopes)
main$h80 <- main$hand * (main$t80 / main$seconds)^s$main$slope
stopifnot(sum(main$seconds < shortest) == 1, sum(main$t80 < shortest) == 4,
          abs(tail(main$h80, 1) - 6.267) < .001)
last <- tail(main, 1)
purple <- "#525586"
tested_point <- function(x, y, colour)
  annotate("point", x = x, y = y, colour = paper, fill = colour, size = 4.1, stroke = 1, shape = 21)
extrapolated_point <- function(x, y, colour)
  annotate("point", x = x, y = y, colour = colour, fill = paper, size = 3.9, stroke = 1.1, shape = 23)
mark_estimates <- function(y, tele, colour) {
  tested <- tele >= shortest
  list(tested_point(main$x[tested], y[tested], colour),
       extrapolated_point(main$x[!tested], y[!tested], colour))
}
ticks <- 10^(0:2)
minor <- as.vector(outer(2:9, 10^(-1:1)))
mid <- as.vector(outer(c(2, 5), 10^(-1:1)))
p <- ggplot(main, aes(x, hand)) +
  annotate("segment", x = -65, xend = 845, y = ticks, yend = ticks, colour = "#9CADA8", linewidth = .47) +
  annotate("segment", x = -65, xend = -65, y = .2, yend = 135, colour = ink, linewidth = .48) +
  annotate("segment", x = -77, xend = -65, y = minor, yend = minor, colour = muted, linewidth = .36) +
  annotate("segment", x = -84, xend = -65, y = mid, yend = mid, colour = ink, linewidth = .44) +
  annotate("segment", x = -65, xend = 845, y = mid, yend = mid, colour = "#D9DFD9", linewidth = .26) +
  annotate("segment", x = -94, xend = -65, y = ticks, yend = ticks, colour = ink, linewidth = .62) +
  # End each dotted guide just before the first digit of the task time.
  geom_segment(data = tasks, aes(x = 802, xend = 936 - 17 * nchar(seconds), y = y, yend = y),
               linewidth = .44, linetype = "13", lineend = "round", colour = accent) +
  geom_point(data = tasks, aes(x = 802, y = y), colour = accent, size = 1.15) +
  write_label(-109, ticks, paste0(ticks, "s"), 3.9, ink, 1, "bold") +
  write_label(-109, mid, paste0(mid, "s"), 3.25, muted, 1) +
  write_label(885, 111, "TASKS OF A SIMILAR LENGTH", 3.55, muted, face = "bold") +
  write_label(948, tasks$y, tasks$seconds, 3.75, accent, hjust = 1, face = "bold") +
  write_label(980, tasks$y, tasks$task, 3.6) +
  tested_point(902, 1.3, ink) +
  write_label(942, 1.3, "Within tested range", 3.65) +
  extrapolated_point(902, .88, ink) +
  write_label(942, .88, "Extrapolated to shorter tasks", 3.65) +
  geom_errorbar(data = last, aes(ymin = lo, ymax = hi), width = 34,
                colour = "#87A9A1", linewidth = .75) +
  geom_line(colour = accent, linewidth = 1.1, lineend = "round") +
  mark_estimates(main$hand, main$seconds, accent) +
  geom_line(aes(y = h80), colour = purple, linewidth = 1, linetype = "42") +
  mark_estimates(main$h80, main$t80, purple) +
  write_label(main$x[1:4] - c(0, 0, 0, 26), main$hand[1:4] * c(1.38, 1.37, 1.32, 1.46), main$lab[1:4],
              3.95, accent, .5, "bold") +
  write_label(main$x[1:4] + c(0, 0, 15, 0), main$h80[1:4] * c(.7, .59, .71, .7), sprintf("%.2fs", main$h80[1:4]),
              3.75, purple, .5, "bold") +
  write_label(last$x - 34, last$hand * 1.05, paste0("Robot completes 50% of task   ", last$lab), 4.25, accent, 1, "bold") +
  write_label(last$x, last$h80 * 1.3, sprintf("%.1fs", last$h80), 4.3, purple, .5, "bold") +
  write_label(311, 3.57, "Robot completes\n80% of task", 4.1, purple, 0, "bold") +
  scale_x_continuous(breaks = main$x, labels = format(main$date, "%b\n%Y"), expand = c(0, 0)) +
  scale_y_log10(breaks = ticks, labels = function(v) paste0(v, "s")) +
  coord_cartesian(xlim = c(-194, 1485), ylim = c(.2, 145), expand = FALSE, clip = "off") +
  labs(title = "How far can a robot get through a task?",
       x = "Model release date", y = "Estimated time for human to complete\n(seconds, log scale)",
       caption = "Two AI models estimated how long the whole task would take a person by hand.") +
  essay_theme(20.8) +
  theme(axis.title.x = element_text(size = 12.6, face = "bold", colour = ink, margin = margin(t = 9), hjust = .302),
        axis.title.y = element_text(angle = 90, size = 12.6, face = "bold", colour = ink, margin = margin(r = 9)),
        axis.text.y = element_blank(),
        axis.text.x = element_text(colour = muted, size = 10.7, lineheight = 1.05, margin = margin(t = 7)))
ggsave("figures/robot_task_length.png", p, device = ragg::agg_png, width = 9.4, height = 7.12, dpi = 300, bg = paper)
one_hour <- hand_seconds(3600) / 60
cat("One hour by remote control, in minutes by hand:", round(setNames(one_hour, s$scenarios$scenario), 1), "\n")

# Reproduce the essay's extrapolation. PI measures partial progress.
# These curves do not identify the probability of finishing a whole task.
# Invert each model's fitted logistic curve in log duration, then apply
# the same time conversion as the figure. Durations are in seconds.
dates <- as.Date(c("2030-12-10", "2036-12-10"))
latest <- max(main$date)
days <- as.numeric(main$date - latest)
future <- as.numeric(dates - latest)
for (fraction in c(.50, .80, .90)) {
  tele <- main$seconds * ((1 - fraction) / fraction)^(1 / slopes)
  hand <- main$hand * (tele / main$seconds)^s$main$slope
  trend <- lm(log2(hand) ~ days)
  # For comparison, also project the fitted rate of growth starting at
  # the latest observation, which sits above the fitted trend for 50% and 80%.
  print(data.frame(progress = fraction, date = dates,
                   below_shortest_test = sum(tele < shortest), latest_hand = tail(hand, 1),
                   doubling_months = 1 / (coef(trend)[[2]] * 30.4375),
                   fitted_hand = 2^predict(trend, data.frame(days = future)),
                   from_latest_hand = tail(hand, 1) * 2^(coef(trend)[[2]] * future)))
}
