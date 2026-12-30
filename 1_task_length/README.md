# How long are the tasks robots can do?

Physical Intelligence (PI) tests its robots on household and workplace tasks. It measures the length of each task by timing an expert who does it by controlling the same robot remotely. Its latest model, π1, gets about halfway through tasks that take the expert 6 minutes 53 seconds.

Remote control is slow, so I wanted to know how long those tasks would take a person using their own hands. PI doesn't publish that. I asked Claude Opus 5.6 and GPT-6.3 Astra to estimate it for 58 of PI's example tasks, then used the estimates to convert PI's results. **The times by hand are estimates by two AI models. Nobody timed people doing these tasks.**

A task that takes 6 minutes 53 seconds by remote control comes out at about **59 seconds by hand**. Other reasonable ways of doing the conversion give 33 to 100 seconds.

![How far robots get through tasks, by model release date](../figures/robot_task_length.png)

## Tasks and questions

The 58 tasks are 36 from Figures 6 and 8 of the [π1 paper](https://www.pi.website/download/pi1.pdf) and 22 more from [PI's web page](https://www.pi.website/blog/pi1). Six tasks appear in both, and I used the paper's times for them. I added five tasks from the [GELLO study](https://arxiv.org/abs/2309.13037), which timed people both by hand and by remote control, as a check on the estimates.

Each question covered one task in a new session, with no tools or web search. The models never saw the remote-control times, and the question didn't mention robots. I asked each model twice about each task, at high effort. For the 36 tasks from the paper, the question gave the number of steps in the task, and I asked again without it as a check. That makes 396 questions. For GPT, I checked the session logs to confirm which model answered and that it used no tools.

[PROMPTS.md](PROMPTS.md) shows full prompts and replies.

## Converting remote-control time to time by hand

Each task's time by hand is the geometric mean of the four estimates. I fitted a straight line to the logs of the two times across the 58 tasks:

time by hand = 59.0 × (remote-control time ÷ 413) ^ 0.783, both in seconds

![Estimated time by hand against remote-control time](figures/fig1_hand_vs_teleop.png)

The gap between the two times is wider for long tasks. Remote control takes about 4 times as long on average, and about 9 times as long for the nine tasks over three minutes.

![Remote-control time divided by estimated time by hand](figures/fig2_ratio_by_length.png)

That wider gap may be misleading. The paper cuts off the instructions for all nine of the longest tasks, so the models had to guess at the missing part. If they guessed too little work, the times by hand are too short. Assuming the same ratio at every length gives 100 seconds instead of 59.

The eight conversions below produce the range in the essay's chart.

![The horizon under eight ways of converting it](figures/fig4_horizon_converted.png)

## Getting further than halfway

PI also fits a curve for each model showing how average progress falls as tasks get longer. I used those curves to find the task length at which each model gets 80% or 90% of the way through, then converted it in the same way. For π1 that gives 6.3 seconds by hand at 80% and 1.7 seconds at 90%.

PI's shortest tasks take about 8 seconds by remote control. Four of the five models' 80% points and all five 90% points fall below that, so they are extrapolations to tasks shorter than any PI tested. The chart marks these with hollow diamonds.

## Projections to 2036

I fitted a separate straight line to the log of task length against release date for PI's five main models. By hand, task length grew about 4.5 times a year at 50% progress, 2.7 times at 80% and 2 times at 90%. Extending the 90% line to December 2036 gives a task of about 22 minutes.

This only shows what happens if the trend continues for ten more years. It rests on five models, and it measures average progress through a task. A robot that gets 90% of the way through on average may rarely finish.

The [interactive page](../docs/index.html) shows all the projections and how much they depend on the choices. To use it, download the file and open it in a browser.

## How good are the estimates?

- On the five GELLO tasks, the models' estimates were 1.6 times the measured times on average. All five take about four seconds by hand, so this says nothing about long tasks.
- Two runs of the same model differed by 7% for the median task. Claude's estimates were 24% longer than GPT's.
- The number of steps matters a lot for long tasks. Without it, the estimate for a 102-step office task drops from 164 to 38 seconds.
- The models can't see the room. PI says clutter makes even simple tasks harder, so the times by hand may be too short.
- PI chose which tasks to publish. They aren't a random sample of the 300 or more it tested.

![Estimated and measured times for the five GELLO tasks](figures/fig3_gello_check.png)

## Every task

“Range” is the models' own estimate of what would cover 8 in 10 attempts. “Gap” is remote-control time divided by estimated time by hand. The full instructions are in [results/by_task.csv](results/by_task.csv).

| Task | Steps | Cut off | Remote control | Estimated by hand | Range | Gap |
|:--|--:|:--:|--:|--:|--:|--:|
| Tape roll pickup |  |  | 5.8 s | 2.6 s | 1 to 6 s | 2.2 |
| Card case pickup |  |  | 10.9 s | 2.9 s | 1 to 7 s | 3.8 |
| Tidy the bathroom organizer | 1 |  | 12.0 s | 2.0 s | 1 to 4 s | 6.1 |
| Essential oil pickup |  |  | 12.5 s | 3.0 s | 2 to 7 s | 4.2 |
| Put the toothpaste away | 2 |  | 14.0 s | 3.2 s | 2 to 6 s | 4.3 |
| File putaway |  |  | 14.6 s | 6.0 s | 3 to 12 s | 2.5 |
| Set up an empty shipping box at the packing corner | 1 |  | 15.0 s | 4.1 s | 2 to 7 s | 3.7 |
| Folder closing |  |  | 15.9 s | 3.5 s | 2 to 8 s | 4.6 |
| Close up the desk supplies | 2 |  | 16.0 s | 4.1 s | 2 to 8 s | 3.9 |
| Set the cake display back up for the pastry counter | 3 |  | 17.0 s | 8.6 s | 5 to 16 s | 2.0 |
| Croissant plating |  |  | 17.5 s | 5.0 s | 2 to 12 s | 3.5 |
| Stand the cinnamon bottle up | 3 |  | 18.0 s | 5.5 s | 3 to 10 s | 3.3 |
| Restock the pegboard | 2 |  | 18.0 s | 5.4 s | 3 to 10 s | 3.3 |
| Reset the table condiments | 3 |  | 18.0 s | 3.7 s | 2 to 7 s | 4.9 |
| Plate stacking |  |  | 18.8 s | 6.0 s | 3 to 12 s | 3.1 |
| Drill case closing |  |  | 18.9 s | 3.7 s | 2 to 8 s | 5.2 |
| Snack trash cleanup |  |  | 19.9 s | 7.0 s | 4 to 12 s | 2.8 |
| Tongs bussing |  |  | 20.5 s | 7.2 s | 3 to 13 s | 2.9 |
| Tape order packing |  |  | 20.7 s | 8.9 s | 5 to 15 s | 2.3 |
| Counter bussing |  |  | 21.3 s | 11.9 s | 7 to 21 s | 1.8 |
| Granola bar in bowl |  |  | 25.0 s | 5.7 s | 3 to 13 s | 4.4 |
| Tidy the student desk next to the TV after class | 2 |  | 25.0 s | 4.7 s | 3 to 8 s | 5.3 |
| Napkin fold |  |  | 25.1 s | 4.7 s | 3 to 9 s | 5.3 |
| Cleaning bucket packing |  |  | 27.7 s | 22.5 s | 12 to 41 s | 1.2 |
| To go box packing |  |  | 29.8 s | 3.7 s | 2 to 8 s | 8.0 |
| Paint cleanup |  |  | 29.9 s | 10.5 s | 6 to 18 s | 2.9 |
| Pack the push pins for a bulletin board job | 2 |  | 30.0 s | 4.2 s | 2 to 7 s | 7.2 |
| Fix a tipped-over bottle | 3 |  | 31.0 s | 3.5 s | 2 to 6 s | 8.9 |
| Prep a box for packing | 8 |  | 32.0 s | 9.4 s | 5 to 16 s | 3.4 |
| Tidy a towel on the counter | 2 |  | 32.0 s | 4.5 s | 3 to 8 s | 7.2 |
| Put the floss picks and toothpaste away | 5 |  | 33.0 s | 7.9 s | 5 to 13 s | 4.2 |
| Makeup bag unzip |  |  | 37.2 s | 4.8 s | 3 to 9 s | 7.7 |
| Notebook stacking |  |  | 38.1 s | 4.9 s | 3 to 10 s | 7.8 |
| Battery packing |  |  | 39.6 s | 8.2 s | 4 to 18 s | 4.8 |
| Tidy the bench at the end of the day | 5 |  | 40.0 s | 8.5 s | 6 to 14 s | 4.7 |
| Hang up a sweater | 2 |  | 42.0 s | 12.2 s | 7 to 20 s | 3.5 |
| Bus the table after a dinner for two | 12 | yes | 44.0 s | 20.0 s | 13 to 32 s | 2.2 |
| Reset the front counter after the morning rush | 11 | yes | 1 min | 26.6 s | 17 to 43 s | 2.3 |
| Unload the dish rack | 3 |  | 1 min | 6.5 s | 4 to 10 s | 9.3 |
| Clean up the back counter at closing | 22 | yes | 1.1 min | 1.2 min | 47 to 114 s | 0.9 |
| Dish putaway |  |  | 1.1 min | 15.4 s | 10 to 25 s | 4.4 |
| Desk supply putaway |  |  | 1.4 min | 11.4 s | 7 to 19 s | 7.4 |
| Clear the drinks round after happy hour | 14 | yes | 1.5 min | 34.5 s | 23 to 54 s | 2.6 |
| Pack the makeup bag for an overnight trip | 14 | yes | 1.6 min | 27.9 s | 19 to 43 s | 3.4 |
| Pack a red tape order and set the yellow caution tape aside | 8 | yes | 1.7 min | 15.3 s | 10 to 26 s | 6.7 |
| Unpack after a work trip | 12 | yes | 1.7 min | 30.6 s | 20 to 48 s | 3.3 |
| Close up the teacher desk at the end of the school day | 12 | yes | 2 min | 26.6 s | 17 to 43 s | 4.5 |
| Put the tools away after a drilling job | 12 | yes | 2.3 min | 25.7 s | 17 to 40 s | 5.4 |
| Sort the kitchen tools | 13 | yes | 2.4 min | 35.5 s | 24 to 54 s | 4.1 |
| Clean up the student desk next to the TV after math class | 10 | yes | 3.3 min | 23.3 s | 15 to 37 s | 8.5 |
| Put the makeup away after getting ready | 26 | yes | 3.6 min | 47.5 s | 31 to 74 s | 4.5 |
| Pack up after a drilling job | 12 | yes | 3.8 min | 23.8 s | 16 to 37 s | 9.6 |
| Clear the back counter for the night | 12 | yes | 5.1 min | 45.9 s | 31 to 70 s | 6.7 |
| Tidy the packing table at the end of the shift | 22 | yes | 13 min | 55.0 s | 38 to 82 s | 14.2 |
| File the meeting notes and reset the desk around them | 102 | yes | 21 min | 2.7 min | 112 to 240 s | 7.7 |
| Serve a party of two drinks and snacks and then dinner | 103 | yes | 21 min | 3.9 min | 165 to 337 s | 5.4 |
| Unload the dry dishes from the dish rack | 71 | yes | 22 min | 2.2 min | 92 to 191 s | 10.0 |
| Wipe the wall whiteboard and put the board and geometry supplies away | 37 | yes | 30 min | 1.7 min | 72 to 152 s | 17.3 |

## Files

- `1_build_tasks.py` holds the tasks I copied from the paper and writes `data/tasks_for_models.json` and `data/remote_control_times.csv`.
- `2_ask_models.py` asks the questions. By default it only prints prompts.
- `3_convert.R` does the conversion and draws the charts on this page. Its numbers are in `results/`.
- `4_essay_chart.R` draws the essay's chart and prints the projections.
- `5_interactive_page.R` builds the interactive page.
- `data/replies.jsonl` has every prompt and reply.
- `data/pi_model_horizons.csv` and `data/pi_progress_curves.json` hold PI's published results for each model, copied from its web page on 28 December 2026. `data/pi_website_tasks.csv` and `data/pi_website_times.csv` hold its example tasks.
