# Compare the estimated times by hand with the remote-control times, convert the 6 min 53 s horizon of Physical
# Intelligence's latest model to time by hand, and draw the four charts in this folder's README.
# Run from the top folder: Rscript 1_task_length/3_convert.R
suppressPackageStartupMessages({library(dplyr); library(tidyr); library(ggplot2); library(jsonlite)})
source("shared/chart_theme.R")

data_dir <- "1_task_length/data"
results <- "1_task_length/results"
figs <- "1_task_length/figures"
HORIZON <- 6 * 60 + 53
gm <- function(x) exp(mean(log(x)))

raw <- stream_in(file(file.path(data_dir, "replies.jsonl")), verbose = FALSE) %>%
  select(id, set, condition, model, rep = "repeat", typical = typical_seconds, low = low_seconds, high = high_seconds)
stopifnot(nrow(raw) == 396, !any(duplicated(raw[c("id", "condition", "model", "rep")])))
key <- read.csv(file.path(data_dir, "remote_control_times.csv")) %>%
  mutate(cut_off = cut_off == "True") %>%
  select(id, teleop_seconds, hand_seconds, steps, cut_off, source)
text <- fromJSON(file.path(data_dir, "tasks_for_models.json")) %>% select(id, room, summary, instruction)

# One number per task: geometric mean of two runs from each of two models.
est <- raw %>%
  mutate(model = ifelse(grepl("opus", model), "opus", "gpt")) %>%
  group_by(id, set, condition) %>%
  summarise(est = gm(typical), opus = gm(typical[model == "opus"]), gpt = gm(typical[model == "gpt"]),
            low = gm(low), high = gm(high), .groups = "drop") %>%
  pivot_wider(names_from = condition, values_from = c(est, opus, gpt, low, high)) %>%
  left_join(key, by = "id") %>% left_join(text, by = "id") %>%
  mutate(ratio = teleop_seconds / est_main, ratio_nosteps = teleop_seconds / est_nosteps) %>%
  arrange(teleop_seconds)
pi1 <- filter(est, set != "gello")
gello <- filter(est, set == "gello")
stopifnot(nrow(pi1) == 58, nrow(gello) == 5)

convert <- function(d, y) {
  m <- lm(log(d[[y]]) ~ log(teleop_seconds), d)
  p <- exp(predict(m, data.frame(teleop_seconds = HORIZON), interval = "confidence"))
  data.frame(n = nrow(d), slope = coef(m)[[2]], slope_lo = confint(m)[2, 1], slope_hi = confint(m)[2, 2],
             at = p[1], lo = p[2], hi = p[3])
}
full <- filter(pi1, !cut_off)
paper_tasks <- filter(pi1, set == "paper")
main <- convert(pi1, "est_main")
bias <- gm(gello$est_main / gello$hand_seconds)
scen <- bind_rows(
  main = main,
  opus = convert(pi1, "opus_main"), gpt = convert(pi1, "gpt_main"),
  paper_steps = convert(paper_tasks, "est_main"),
  paper_nosteps = convert(paper_tasks, "est_nosteps"),
  full_only_fit = convert(full, "est_main"),
  .id = "scenario") %>%
  bind_rows(data.frame(scenario = "full_constant", n = nrow(full), slope = 1, at = HORIZON / gm(full$ratio)),
            data.frame(scenario = "gello_scaled", n = nrow(pi1), slope = main$slope, at = main$at / bias))

lev <- c("Under 30 s", "30 s to 1 min", "1 to 3 min", "Over 3 min")
band <- function(x) cut(x, c(0, 30, 60, 180, Inf), lev, right = FALSE)
bands <- pi1 %>% mutate(band = band(teleop_seconds)) %>% group_by(band) %>%
  summarise(n = n(), cut_off = sum(cut_off), lowest = min(ratio), highest = max(ratio), ratio = gm(ratio), .groups = "drop")

# Seconds per manipulation step, for the paper's tasks (the only ones with a step count).
per_step <- paper_tasks %>% mutate(over3 = teleop_seconds > 180) %>% group_by(over3) %>%
  summarise(n = n(), hand = gm(est_main / steps), teleop = gm(teleop_seconds / steps), .groups = "drop")

# Trend: PI's own five-model horizon series, converted with the main fit.
pts <- read.csv(file.path(data_dir, "pi_model_horizons.csv")) %>% filter(in_pi_trend_line) %>% mutate(date = as.Date(date))
fit <- lm(log(est_main) ~ log(teleop_seconds), pi1)
pts$hand <- exp(predict(fit, data.frame(teleop_seconds = pts$seconds)))
doubling_months <- function(y) 1 / coef(lm(log2(y) ~ as.numeric(date), pts))[[2]] / 30.4375

within <- raw %>% filter(condition == "main", set != "gello") %>% group_by(id, model) %>%
  summarise(r = max(typical) / min(typical), .groups = "drop")
out <- list(horizon_teleop_seconds = HORIZON, main = as.list(main), scenarios = scen, bands = bands, per_step = per_step,
            ratio_all = gm(pi1$ratio), ratio_full = gm(full$ratio), n_full = nrow(full), max_full = max(full$teleop_seconds),
            slower_than_teleop = pi1$id[pi1$ratio < 1], model_gap = gm(pi1$opus_main / pi1$gpt_main),
            median_repeat_gap = median(within$r),
            gello = gello %>% select(id, hand_seconds, est_main, opus_main, gpt_main, teleop_seconds, ratio),
            gello_bias = bias, gello_true_ratio = gm(gello$teleop_seconds / gello$hand_seconds),
            doubling_months_teleop = doubling_months(pts$seconds), doubling_months_hand = doubling_months(pts$hand),
            trend = pts %>% select(model, seconds, hand),
            in_range_at_horizon = convert(pi1, "low_main")$at,
            in_range_at_horizon_hi = convert(pi1, "high_main")$at)
write_json(out, file.path(results, "summary.json"), auto_unbox = TRUE, pretty = TRUE, digits = 5)
write.csv(est %>% select(id, set, room, summary, instruction, cut_off, steps, teleop_seconds, est_main, low_main, high_main,
                         opus_main, gpt_main, est_nosteps, ratio, hand_seconds, source) %>%
            mutate(across(c(est_main:ratio), ~ round(.x, 2))),
          file.path(results, "by_task.csv"), row.names = FALSE)

# Figures ---------------------------------------------------------------------------------------------------------
blue <- "#2F6F8F"; red <- "#C0533E"
theme_set(theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(), plot.title = element_text(face = "bold"), plot.title.position = "plot",
        plot.subtitle = element_text(colour = "grey30", margin = margin(b = 10)),
        plot.caption = element_text(colour = "grey45", hjust = 0), plot.caption.position = "plot",
        plot.margin = margin(10, 16, 8, 10)))
secs <- function(x) ifelse(x < 60, paste(x, "s"), paste(x / 60, "min"))
save <- function(name, p, w, h) ggsave(file.path(figs, name), p, width = w, height = h, dpi = 300, bg = "white")

# label positions chosen by hand so that no label covers a point
named <- tribble(~id, ~lab, ~x, ~y, ~h,
  "tape-roll-pickup", "Pick up a tape roll", 7.4, 1.6, 0,
  "cleaning-bucket-packing", "Pack the cleaning bucket", 21, 33, 1,
  "mixing-bowl", "Put away a mixing bowl", 72, 5.2, 0,
  "back-counter-closing", "Clean up the back counter", 50, 92, 1,
  "party-of-two", "Serve and clear\na meal for two", 1000, 275, 1,
  "whiteboard", "Wipe the\nwhiteboard", 1950, 62, 1,
  "packing-table", "Tidy the packing table", 800, 42, 0.5) %>%
  left_join(select(pi1, id, teleop_seconds, est_main), by = "id")
line <- data.frame(teleop_seconds = exp(seq(log(5.8), log(1800), length.out = 100)))
line <- cbind(line, exp(predict(fit, line, interval = "confidence")))
p1 <- ggplot(pi1, aes(teleop_seconds, est_main)) +
  geom_abline(slope = 1, intercept = 0, colour = "grey60", linetype = "dashed") +
  annotate("text", x = 150, y = 210, label = "Same time either way", colour = "grey45", size = 3.3, hjust = 1) +
  geom_ribbon(data = line, aes(y = fit, ymin = lwr, ymax = upr), fill = "grey50", alpha = 0.18) +
  geom_line(data = line, aes(y = fit), colour = "grey25", linewidth = 0.7) +
  annotate("segment", x = HORIZON, xend = HORIZON, y = 1.2, yend = main$at, linetype = "dotted", colour = "grey20") +
  annotate("segment", x = 4.5, xend = HORIZON, y = main$at, yend = main$at, linetype = "dotted", colour = "grey20") +
  annotate("text", x = 4.7, y = main$at * 1.16, hjust = 0, size = 3.5, fontface = "bold",
           label = paste("about", round(main$at), "seconds by hand")) +
  annotate("text", x = HORIZON * 1.07, y = 1.45, hjust = 0, size = 3.5, fontface = "bold",
           label = "\u03c01's horizon:\n6 min 53 s") +
  geom_segment(data = named, aes(x = x, y = y, xend = teleop_seconds, yend = est_main), colour = "grey65", linewidth = 0.3) +
  borderless_label(data = named, aes(x = x, y = y, label = lab, hjust = h), size = 3, colour = "grey20", lineheight = 0.9,
                   fill = "white", label.padding = unit(0.12, "lines")) +
  geom_point(aes(colour = cut_off), size = 2.2, alpha = 0.85) +
  scale_colour_manual(values = c(`FALSE` = blue, `TRUE` = red),
                      labels = c("Full instruction published", "Instruction cut off in the paper")) +
  scale_x_log10(breaks = c(5, 10, 30, 60, 120, 300, 600, 1800), labels = secs) +
  scale_y_log10(breaks = c(2, 5, 10, 30, 60, 120, 300), labels = secs) +
  coord_cartesian(xlim = c(5, 2100), ylim = c(1.4, 330)) +
  labs(title = "Tasks that take minutes by remote control are estimated to take far less by hand",
       subtitle = "58 of Physical Intelligence's example tasks. Both axes are on a log scale.",
       x = "Time for an expert controlling the robot remotely", y = "Estimated time for a person using their own hands",
       colour = NULL) +
  theme(legend.position = "top", legend.justification = "left", legend.margin = margin(0, 0, 0, -8))
save("fig1_hand_vs_teleop.png", p1, 8, 6)

p2 <- ggplot(bands, aes(band, ratio)) +
  geom_col(fill = blue, width = 0.62) +
  geom_text(aes(label = sprintf("%.1f times", ratio)), vjust = -0.5, size = 3.8, fontface = "bold") +
  scale_x_discrete(labels = setNames(sprintf("%s\n%d tasks, %d cut off", bands$band, bands$n, bands$cut_off), bands$band)) +
  scale_y_continuous(expand = expansion(c(0, 0.12))) +
  labs(title = "The estimated gap is widest for the nine tasks over three minutes",
       subtitle = "Remote-control time divided by estimated own-hands time (geometric mean)",
       x = "Remote-control time for the task", y = "Times longer by remote control") +
  theme(panel.grid.major.x = element_blank())
save("fig2_ratio_by_length.png", p2, 7, 4.4)

gello_labels <- c("gello-hat" = "Hang up\na cap", "gello-towel" = "Fold\na towel", "gello-usb" = "Plug in a\nUSB cable",
                  "gello-mask" = "Take a mask\nout of a case", "gello-banana" = "Move a banana\nacross a table")
g <- gello %>% transmute(task = factor(gello_labels[id], gello_labels), Measured = hand_seconds, Estimated = est_main) %>%
  pivot_longer(-task, names_to = "what", values_to = "s") %>% mutate(what = factor(what, c("Measured", "Estimated")))
p3 <- ggplot(g, aes(task, s, fill = what)) +
  geom_col(position = position_dodge(0.72), width = 0.66) +
  geom_text(aes(label = sprintf("%.1f", s)), position = position_dodge(0.72), vjust = -0.5, size = 3.5) +
  scale_fill_manual(values = c(Measured = "grey55", Estimated = blue),
                    labels = c("Measured (12 people)", "Estimated by the models")) +
  scale_y_continuous(expand = expansion(c(0, 0.12))) +
  labs(title = "On five tasks with real timings, the models' estimates were too long",
       subtitle = "Seconds for a person using their own hands", x = NULL, y = "Seconds", fill = NULL) +
  theme(panel.grid.major.x = element_blank(), legend.position = "top", legend.justification = "left",
        legend.margin = margin(0, 0, 0, -8))
save("fig3_gello_check.png", p3, 7, 4.4)

scenario_labels <- c(
  main = "Main estimate: both models, all 58 tasks", opus = "Claude Opus 5.6 only", gpt = "GPT-6.3 Astra only",
  paper_steps = "The paper's 36 tasks, with step counts", paper_nosteps = "The same 36 tasks, without step counts",
  full_only_fit = "Trend in the 39 tasks with full\ninstructions, extended to 7 minutes",
  full_constant = "Same ratio at every length, from the\ntasks with full instructions",
  gello_scaled = "Illustration: main estimate, shortened\nby the error in Figure 3")
s4 <- scen %>% mutate(lab = factor(scenario_labels[scenario], rev(scenario_labels)))
p4 <- ggplot(s4, aes(at, lab)) +
  geom_col(aes(fill = scenario == "main"), width = 0.62, show.legend = FALSE) +
  geom_text(aes(label = paste(round(at), "s")), hjust = -0.25, size = 3.7, fontface = "bold") +
  scale_fill_manual(values = c(`TRUE` = blue, `FALSE` = "#9DBDCB")) +
  scale_x_continuous(expand = expansion(c(0, 0.12))) +
  labs(title = "\u03c01's 6 min 53 s horizon, converted to own-hands time",
       subtitle = "Main estimate and what changes under other choices",
       x = "Seconds for a person using their own hands", y = NULL) +
  theme(panel.grid.major.y = element_blank(), axis.text.y = element_text(size = 10, colour = "grey15"))
save("fig4_horizon_converted.png", p4, 7.6, 4.8)

print(as.data.frame(scen), digits = 3); print(as.data.frame(bands), digits = 3)
str(out[c("ratio_all", "ratio_full", "n_full", "max_full", "slower_than_teleop", "model_gap", "median_repeat_gap",
          "gello_bias", "gello_true_ratio", "doubling_months_teleop", "doubling_months_hand", "in_range_at_horizon",
          "in_range_at_horizon_hi")])
print(out$trend); print(per_step)
