# How much of India's work could robots do?

I estimated the share of all hours worked in India that robots could do, in 2026 and 2036. An Indian labour survey gives the mix of jobs. Claude broke each job into tasks and estimated how much time robots could save on each one and what that would cost.

![Share of work in India robots could do](../figures/india_robot_index.png)

- **Technically feasible** is the share of hours robots could save, ignoring cost. It is 36.6% with today's technology and 48.7% with the technology Claude expects in 2036.
- **Economically feasible** counts only the tasks where Claude also expects robots to make the work cheaper. It is 1.7% in 2026 and 5.7% in 2036.

**These are one model's judgements, and I haven't checked them against real robots or prices.** The estimates come from Claude alone, and another model could give very different numbers. [Two versions of Claude](#two-versions-of-claude) already differ a lot.

## Survey and sampling

The jobs come from India's [2025 Periodic Labour Force Survey](https://microdata.gov.in/NADA/index.php/catalog/284), in a [public conversion](https://github.com/Vonter/india-plf-survey/tree/1c5cdf139bb82305bf510b91c77c57d0c446436d) of the official release. I used everyone aged 15 or over with paid or unpaid work in the survey week, weighted by hours worked. A “job” is a combination of occupation, industry, type of employment, and rural or urban area.

There are over 36,000 such combinations, so I picked 200 to represent them:

1. The 40 largest groups, using detailed industries. These cover 32.5% of hours.
2. The 110 largest of the remaining groups, using broader industries. These cover another 33.8%.
3. A random draw of 50 from everything left, with larger groups more likely to be picked. These are weighted up to represent the last 33.7% of hours.

The first 150 cover 66% of hours, so a third of the index rests on 50 randomly drawn jobs. Ten of the 200 groups come from a single survey respondent, which makes their descriptions less reliable.

[data/jobs.csv](data/jobs.csv) lists the 200 jobs with their weights. It contains no individual records.

## Time and cost estimates

Each question went to Claude in a new session, with no tools or web search. There were four for each job.

1. **Tasks.** List 20 tasks that make up the job.
2. **Time shares.** What share of working time does each task take?
3. **Time saved.** For every 100 minutes spent on each task, how many could robots save, ignoring cost? The answer had to allow for setup, supervision and checking.
4. **Cost.** What would the work cost using robots, if the usual way of doing it in India costs 100? This includes the remaining labour, financing, maintenance and energy.

I asked the last two about 2026 and 2036 separately. [PROMPTS.md](PROMPTS.md) shows all four prompts in full with Claude's replies.

The index adds up, over 4,000 tasks, each task's share of India's working hours times the share of its time that robots could save. The economically feasible version leaves out every task where Claude's cost estimate is 100 or more. I use Claude's median estimate throughout. It also gave a 5th and 95th percentile for each number, which are in [results/tasks.csv](results/tasks.csv).

Some things to know when reading the numbers:

- The mix of jobs and tasks stays as it is today. The index doesn't forecast how many people will lose work or how fast firms will adopt robots.
- Time and cost were separate questions, so Claude may have had different robots in mind when answering each.
- The questions also asked about AI software, and about software and robots together. The index uses only the answers about robots. The other answers are in the saved replies.
- Some replies broke the requested format, so I asked again, with extra formatting instructions after repeated failures. Those replies are in the files too. For the main run there were 175 of them, alongside 800 valid ones.
- The cost question says “Write X or N” but never explains N. This was a leftover from an earlier version, where N meant that no US supplier was available. I rejected replies that used it, and 36 of those 175 failed only for that reason. Counting N as “not feasible” instead would leave the index at 1.7% and 5.7%.

## Two versions of Claude

Claude Opus 5.5 wrote the task lists and time shares on 21 December 2026. Opus 5.6 gave the time savings and costs in the essay on 22 December. I also asked Opus 5.5 the same time and cost questions twice, using the same tasks.

| Run | Technically feasible, 2026 | 2036 | Economically feasible, 2026 | 2036 |
|:--|--:|--:|--:|--:|
| Opus 5.6, 22 December (used in the essay) | 36.6% | 48.7% | 1.7% | 5.7% |
| Opus 5.5, 22 December | 21.7% | 26.0% | 0.9% | 3.9% |
| Opus 5.5, 21 December | 32.6% | 43.1% | 1.4% | 4.6% |

The first Opus 5.5 run changed partway through. For the first 140 jobs its answers were close to Opus 5.6's, and for the last 60 they were close to the later Opus 5.5 run. Its formatting changed at the same point. I don't know why, so I don't use that run.

The three runs disagree about how much robots could do. They agree that only a small part of it would be cheaper than paying people in India.

## Files

- `1_sample_jobs.py` picks the 200 jobs from the survey.
- `2_ask_claude.py` asks the questions. By default it only prints prompts.
- `3_score.py` calculates the index from the saved replies.
- `4_essay_chart.R` draws the chart.
- `data/job_labels.csv` has the short job names, and fuller descriptions of ten jobs written individually. The other descriptions are put together from the survey's categories.
- `data/replies_*.jsonl` have the prompts and replies: one file for the task lists and time shares, then one for each run in the table above. I also ran other versions of these questions that the essay doesn't use and that aren't included here, such as estimates for 2030 and a second list of tasks for each job.
- `results/` has the index, and the estimates for every job and task.
