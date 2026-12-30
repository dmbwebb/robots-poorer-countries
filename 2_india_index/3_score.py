"""Turn the saved replies into the index. Makes no new calls.

  python3 2_india_index/3_score.py

Technically feasible: each task's share of all hours worked in India x the share of its time robots could save, summed over
4,000 tasks. Economically feasible: the same sum over only the tasks where Claude's median cost with robots is below 100,
the cost of the usual way of doing the work in India in the same year.

Writes results/index.csv, results/tasks.csv and results/jobs.csv.
"""
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "shared"), str(HERE)]
from ask import read_csv, read_jsonl, write_csv

q = import_module("2_ask_claude")
jobs = read_csv(HERE / "data" / "jobs.csv")
weight = {r["job"]: float(r["weight_pct"]) for r in jobs}
assert len(jobs) == 200 and abs(sum(weight.values()) - 100) < 1e-8
RUNS = {"Opus 5.6, 22 December (used in the essay)": ("replies_opus_5_6.jsonl", "claude-opus-5-6"),
        "Opus 5.5, 22 December": ("replies_opus_5_5.jsonl", "claude-opus-5-5"),
        "Opus 5.5, 21 December": ("replies_opus_5_5_first_run.jsonl", "claude-opus-5-5")}


def first_valid(file, model, tasks=None):
    """Check each saved prompt against the prompt builder and return the first valid answer to each question."""
    answers, retries = {}, 0
    # Task lists come first, because the prompts about time shares contain them.
    for r in sorted(read_jsonl(HERE / "data" / file), key=lambda r: (r["question"] != "tasks", r["attempt"])):
        job, question, year = r["job"], r["question"], r["year"]
        key = job, question, year
        assert key not in answers, f"{key} was asked again after a valid reply"
        if question == "shares":  # its prompt lists the tasks from an earlier reply in the same file
            job_tasks = answers[job, "tasks", None]
        else:
            job_tasks = tasks[job] if tasks else None
        text = q.build_prompt(job, question, year, job_tasks)
        assert r["prompt"].startswith(text) and r["system"] == q.SYSTEM and r["model"] == model and r["effort"] == "medium"
        note = r["prompt"][len(text):]
        assert note in {q.retry_note(question, a) for a in range(r["attempt"] + 1)}, (key, r["attempt"], note)
        try:
            answers[key] = q.read_answer(question, r["reply"])
        except ValueError:
            retries += 1
    print(f"{file}: {len(answers)} answers, {retries} replies in the wrong format")
    return answers


lists = first_valid("replies_task_lists.jsonl", "claude-opus-5-5")
tasks = {j: lists[j, "tasks", None] for j in weight}
hours = {}  # each task's percentage of all hours worked in India
for j in weight:
    shares = lists[j, "shares", None]
    hours[j] = [weight[j] * s / sum(shares) for s in shares]

index, task_rows, job_rows = [], [], []
for run, (file, model) in RUNS.items():
    answers = first_valid(file, model, tasks)
    assert len(answers) == 200 * 2 * 2
    for year in q.YEARS:
        total = dict(technically_feasible_pct=0, economically_feasible_pct=0)
        for j in weight:
            own = dict.fromkeys(total, 0)
            for i in range(20):
                # Each row covers LLM software, robots and both combined. The index uses only robots.
                _, _, minutes, _, _, why_time, _ = answers[j, "time", year][i]
                _, _, cost, _, _, why_cost, _ = answers[j, "cost", year][i]
                minutes_low, minutes_median, minutes_high = minutes
                cost_low, cost_median, cost_high = (None, None, None) if cost == "X" else cost  # "X" = not technically feasible
                cheaper = cost_median is not None and cost_median < 100
                gain = hours[j][i] * minutes_median / 100
                own["technically_feasible_pct"] += gain
                own["economically_feasible_pct"] += gain * cheaper
                if "essay" in run:
                    task_rows.append(dict(job=j, task_number=i + 1, year=year, task=tasks[j][i],
                                          share_of_all_hours_pct=round(hours[j][i], 6), minutes_saved_per_100=minutes_median,
                                          minutes_low=minutes_low, minutes_high=minutes_high,
                                          cost_vs_usual_100=cost_median, cost_low=cost_low, cost_high=cost_high,
                                          cheaper_with_robots=cheaper, reason_time=why_time, reason_cost=why_cost))
            for k in total:
                total[k] += own[k]
            if "essay" in run:
                job_rows.append(dict(job=j, year=year, weight_pct=round(weight[j], 6),
                                     **{k: round(100 * v / weight[j], 3) for k, v in own.items()}))
        index.append(dict(run=run, year=year, **{k: round(v, 4) for k, v in total.items()}))
        print(run, year, {k: round(v, 2) for k, v in total.items()})

details = {r["job"]: dict(label=r["label"], sector=r["sector"], area=r["area"]) for r in jobs}
write_csv(HERE / "results" / "index.csv", index)
write_csv(HERE / "results" / "tasks.csv", [{"job": r["job"], "label": details[r["job"]]["label"], **r} for r in task_rows])
write_csv(HERE / "results" / "jobs.csv", [{"job": r["job"], **details[r["job"]], **r} for r in job_rows])
