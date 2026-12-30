# Build the interactive page of projections: https://www.duncan-webb.com/robots-poorer-countries/
# Run from the top folder, after 3_convert.R: Rscript 1_task_length/5_interactive_page.R
suppressPackageStartupMessages({library(ggplot2); library(dplyr); library(jsonlite)})
data_dir <- "1_task_length/data"
s <- fromJSON("1_task_length/results/summary.json")
models <- read.csv(file.path(data_dir, "pi_model_horizons.csv")) |>
  filter(in_pi_trend_line) |> mutate(date = as.Date(date)) |> arrange(date)
fits <- fromJSON(file.path(data_dir, "pi_progress_curves.json"))
models$b <- fits$slope[match(models$model, fits$model)]
stopifnot(nrow(models) == 5, all(models$b > 0))
latest <- max(models$date)
colours <- c("50" = "#14615F", "80" = "#B6401C", "90" = "#525586")
conv <- function(t) s$main$at * (t / s$horizon_teleop_seconds)^s$main$slope
# Reconstruct each threshold on PI's logistic curves, then fit a separate
# straight line in log duration over the five release dates for each one.
series <- bind_rows(lapply(c(50, 80, 90), function(p) {
  models |> transmute(model, date, progress = as.character(p), b,
    remote = seconds * ((100 - p) / p)^(1 / b), hand = conv(remote))
}))
dates <- as.Date(paste0(2027:2036, "-12-10"))
times <- c(latest, dates)
days_ahead <- as.numeric(times - latest)
scenarios <- list()
for (unit in c("hand", "remote")) {
  h <- series |> mutate(y = .data[[unit]], day = as.numeric(date - latest))
  by_progress <- split(h, h$progress)
  for (start in c("fit", "latest")) {
    forecasts <- lapply(by_progress, function(g) {
      fit <- lm(log2(y) ~ day, g)
      slope <- coef(fit)[[2]]
      base <- if (start == "fit") coef(fit)[[1]] else log2(tail(g$y, 1))
      data.frame(progress = g$progress[1], date = times,
                 y = 2^(base + days_ahead * slope), months = 1 / (slope * 30.4375))
    })
    scenarios[[paste(unit, start, sep = "_")]] <- bind_rows(forecasts)
  }
}
stopifnot(abs(scenarios$hand_fit$y[22] / 3600 - 25.622) < .01,
          abs(scenarios$hand_latest$y[16] / 60 - 5.1728) < .01,
          abs(series$remote[10] - 23.55) < .01)
font <- "shared/fonts/PaperMono.woff2"
# Data marks in the SVG receive accessible labels and actions in the template.
plot_svg <- function(key, mobile) {
  unit <- strsplit(key, "_")[[1]][1]
  obs <- series |> mutate(y = .data[[unit]])
  forecast <- scenarios[[key]]
  breaks <- c(1, 60, 3600, 86400, 31557600)
  labels <- c("1 sec", "1 min", "1 hr", "1 day", "1 yr")
  if (unit == "remote") { breaks <- c(breaks, 31557600 * 1000); labels <- c(labels, "1,000 yr") }
  years <- if (mobile) c(2024, 2026, 2030, 2036) else c(2024, 2026, 2028, 2030, 2032, 2034, 2036)
  label_size <- if (mobile) 10.2 else 11.2
  p <- ggplot(mapping = aes(date, y, colour = progress, group = progress)) +
    annotate("rect", xmin = latest, xmax = max(dates) + 40, ymin = min(obs$y) * .9, ymax = max(forecast$y) * 1.28,
             fill = "#F1EFE7") +
    geom_hline(yintercept = breaks, colour = "#C6CEC7", linewidth = .34) +
    geom_vline(xintercept = latest, colour = "#859591", linewidth = .38) +
    geom_line(data = obs, linewidth = .73) +
    geom_line(data = forecast, linewidth = .8, linetype = "42") +
    geom_point(data = obs, shape = 21, aes(fill = progress), colour = "#FFFEF9", stroke = .6,
               size = if (mobile) 2.5 else 3) +
    geom_point(data = filter(forecast, date %in% dates[c(4, 10)]), shape = 21, fill = "#FFFEF9", stroke = 1.15, size = 3.2) +
    scale_y_log10(breaks = breaks, labels = labels, expand = expansion(mult = c(.06, .055))) +
    scale_x_date(breaks = as.Date(paste0(years, "-12-10")), date_labels = "%Y", expand = expansion(mult = c(.038, .04))) +
    scale_colour_manual(values = colours) + scale_fill_manual(values = colours) +
    guides(colour = "none", fill = "none") + theme_void() +
    theme(axis.text = element_text(family = "mono", size = label_size, colour = "#475955"),
          axis.text.x = element_text(margin = margin(t = 7)), axis.text.y = element_text(margin = margin(r = 7)),
          plot.margin = margin(7, if (mobile) 10 else 1, 5, 2))
  svg <- svglite::stringSVG(print(p), width = if (mobile) 4.6 else 9.2, height = if (mobile) 3.7 else 3.55,
                            bg = "transparent", standalone = FALSE)
  svg <- gsub("font-weight: 0;", "font-weight: 475;", svg, fixed = TRUE)
  svg <- gsub("font-family: [^;]+;", "font-family: Paper,monospace;", svg)
  stopifnot(lengths(regmatches(svg, gregexpr("<circle ", svg, fixed = TRUE))) == 21)
  svg
}
charts <- list()
for (key in names(scenarios)) for (mobile in c(FALSE, TRUE))
  charts[[paste0(key, if (mobile) "_sm" else "_lg")]] <- as.character(plot_svg(key, mobile))
bundle <- list(obs = series, forecast = scenarios, charts = charts, conversions = s$scenarios)
html <- paste(readLines("1_task_length/interactive_page_template.html", warn = FALSE), collapse = "\n")
html <- sub("@@FONT@@", base64enc::base64encode(font), html, fixed = TRUE)
html <- sub("@@DATA@@", toJSON(bundle, auto_unbox = TRUE, digits = 12), html, fixed = TRUE)
writeLines(html, "docs/index.html")
