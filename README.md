# How worried should poorer countries be about robots?

This repository has the prompts, data and code behind the original estimates and charts in my essay of that name. There are three exercises, and a script for the smaller calculations in the footnotes.

1. **[How long are the tasks robots can do?](1_task_length)** Physical Intelligence measures its robots on tasks timed by remote control. I used Claude and GPT to estimate how long the same tasks take a person by hand.
2. **[How much of India's work could robots do?](2_india_index)** Claude estimated how much time robots could save, and at what cost, on 4,000 tasks in 200 Indian jobs.
3. **[Would robots help the US and China undercut India's exports?](3_export_prices)** Claude estimated what a US buyer would pay for the same order from India, the US and China, depending on how fast robots improve.
4. **[Smaller calculations](4_footnotes)** cover the cost of an hour of robot work, wages, production growth and the number of robots needed.

**Most of the numbers in the three exercises are estimates by AI models, and I haven't checked them against real robots, prices or timings except where a page says so.** Each page describes the method and its limits.

## Where to find the essay's numbers

- **Task length.** The chart, the 59 seconds and 33 to 100 seconds by hand, the growth of about 2 to 4.5 times a year and the 22-minute projection for 2036 are in [1_task_length](1_task_length). An [interactive page](docs/index.html) has the other projections. To use it, download the file and open it in a browser.
- **India.** The chart, and the shares of work robots could do (37% now and 49% in 2036) or do more cheaply (1.7% and 5.7%), are in [2_india_index](2_india_index).
- **Exports.** The chart, the price ratios, the comparison with China and the effect of asking differently are in [3_export_prices](3_export_prices).
- **Everything else I calculated** is in [4_footnotes](4_footnotes), including the $1.86 an hour, the 21 million robots, and the shares of workers in white-collar jobs and agriculture.

Figures that the essay takes directly from other people's work are linked in the essay and aren't repeated here.

## Prompts

Exercises 1 to 3 each have a `PROMPTS.md` with full prompts and replies for one example. The `replies` files in each `data` folder have all the prompts and replies behind the numbers here. For India and exports, that includes the replies I rejected for breaking the requested format. The scripts check that they still build the exact text of every saved prompt.

## How I used AI

AI models are part of the method here, because their estimates are the data. I also used AI coding tools (Claude and Codex) to write the code and draft these pages. I chose the questions, designed and directed the exercises, and decided what to use.

## Rebuilding the results

The estimates and charts can be rebuilt from the saved replies without asking a model anything:

```sh
Rscript -e 'install.packages(c("tidyverse", "jsonlite", "ragg", "systemfonts", "svglite", "base64enc"))'
sh rebuild.sh
```

This needs Python 3.9 or later, with no extra packages, and R. I tested it with R 4.3 and with versions 3.5 and 4.0 of ggplot2. It takes a few seconds. The numbers should come out the same, but charts can differ by a few pixels between versions of R's packages.

Three steps are separate because they need outside data or cost money:

- `2_india_index/1_sample_jobs.py` picks the 200 jobs, and needs the survey file and pandas.
- `3_export_prices/1_download_sources.py` and `2_choose_goods.py` pick the goods, and need trade data that I can't republish.
- The scripts that ask the models only do so with `--run`. They use the Claude Code and Codex command-line tools. New answers will differ from the saved ones.

## Licence

The code is under the [MIT licence](LICENSE). My data, charts and text are under [CC BY 4.0](LICENSE-DATA.md), which also lists the material that belongs to others.

Duncan Webb, December 2026
