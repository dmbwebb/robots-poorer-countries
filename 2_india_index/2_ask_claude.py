"""Ask Claude what each job involves, then how much time robots could save on each task and at what cost.

Four questions per job, each in its own session:
  tasks    List 20 tasks that make up the job.
  shares   What share of working time does each take?
  time     How many of every 100 minutes could be saved? (2026 and 2036, ignoring cost)
  cost     What would the work cost, with the usual way of doing it = 100? (2026 and 2036)

This is a tidied version of the script I ran on 21 and 22 December 2026. 3_score.py checks that it still builds the exact
text of every prompt in the saved replies.

  python3 2_india_index/2_ask_claude.py                  show the four prompts for one job, without asking anything
  python3 2_india_index/2_ask_claude.py --run OUT.jsonl  ask everything again (1,200 questions) and save to a new file
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import append_jsonl, ask_claude, parse_json, read_csv, read_jsonl

JOBS = {r["job"]: r["description"] for r in read_csv(HERE / "data" / "jobs.csv")}
YEARS = (2026, 2036)
TASK_MODEL, ESTIMATE_MODEL = "claude-opus-5-5", "claude-opus-5-6"
SYSTEM = "You are contributing estimates for an economics research pilot on work in India. Answer the question directly in the requested format."

TASKS = """List 20 distinct, non-overlapping tasks that together account for this worker's working hours over a typical year today in India. Count work on the job, excluding commuting and looking for work. For a broad group cover its mix of work. Return only a JSON array of 20 short task descriptions, each a string."""
SHARES = """What percentage of this worker's annual working time goes to each task? Return only a JSON array of 20 percentages in task order, one number per task, summing to 100."""
WHEN = {2026: "Use technology available today, December 2026.",
        2036: "Use technology you predict will be available in December 2036, including existing capabilities."}
OPTIONS = """Assess three options. LLM software includes multimodal tools and agents that use apps, browse, and write, test and run code or build custom software. Robotics requires a programmable robot doing physical work, including specialised machines, flexible humanoids and autonomous vehicles, with or without LLMs. Ordinary software or machinery alone does not count.
For the third option, assess the best achievable result directly if both technologies are available. Either can be used alone or they can work together. Keep output and quality equivalent. Allow reasonable changes to how the work is organised."""
TIME = """For every 100 human minutes currently spent on each task in India, how many could the technology save on that whole task? Count total human work, including setup spread over use, supervision, exceptions and checks. Ignore cost and adoption. Report minutes saved from 0 to 100, with zero for no saving."""
COST = """Assess deployment in India.
Give the average total cost per equivalent unit of task output with the technology, relative to conventional production in India at that date = 100. Include remaining labour, capital and financing, setup, software, energy and upkeep spread over realistic use. Judge prices and scale yourself. Values can exceed 100. Where the route is technically infeasible use "X" instead of an estimate. High cost alone is not infeasibility.
Value unpaid family work and self-employed labour at the local cost of hiring someone for equivalent work.
Write X or N as a single string in an estimate field when applicable."""
RANGES = """For each estimate give [P5,P50,P95]: your 5th, 50th and 95th percentiles. The outer two give your central 90% uncertainty interval for the estimate, not the spread across individual workers or firms."""
FORMAT = """Return only a JSON array of 20 rows in order. Each row has seven fields [task_number, LLM_estimate, robot_estimate, combined_estimate, LLM_reason, robot_reason, combined_reason]. Each numeric estimate is one array of three ordered numbers. For each reason use a short concrete phrase."""


def build_prompt(job, question, year=None, tasks=None):
    start = f"Consider {JOBS[job]}."
    if question == "tasks":
        return start + "\n" + TASKS
    numbered = [f"{i}. {t}" for i, t in enumerate(tasks, 1)]
    if question == "shares":
        return "\n".join([start, SHARES, *numbered])
    return "\n".join([start, WHEN[year], OPTIONS, TIME if question == "time" else COST, RANGES, FORMAT, *numbered])


def retry_note(question, attempt):
    """Extra formatting instructions added to the prompt after replies that did not follow the format."""
    if attempt < 2:
        return ""
    if attempt < 4:
        return "\nCheck the requested format, row count and numbers before replying. Return complete JSON only."
    if question == "shares":
        return "\nUse exactly 20 numbers. Check the total silently. Output one flat JSON array and nothing else."
    if question == "tasks":
        return "\nReturn exactly 20 strings inside a single JSON array, without any surrounding text."
    if attempt < 8:
        missing = " For missing estimates write a bare JSON string, never an array containing a string." if question == "cost" else ""
        return ("\nUse exactly seven fields in each row including the integer task number and all three brief reasons."
                + missing + " Return one JSON array only.")
    estimate = "a triple of numbers" if question == "time" else 'a triple of numbers or a single string ("X")'
    note = ("\nWrite the final answer once. No draft or replacement arrays, placeholders or prose. "
            "Use integer IDs 1 to 20, each followed by three estimates and three reasons, even for unavailable options. "
            f"Each estimate is {estimate}. Use brackets only for numeric triples, rows and the full list.")
    if attempt >= 11:
        note += " Write all 20 rows on one line. Keep each of the three explanations in its own string."
    return note


def is_number(x):
    return type(x) in (int, float) and x == x and abs(x) != float("inf")


def read_answer(question, reply):
    """Return the 20 answers, or raise ValueError if the reply breaks the requested format."""
    rows = parse_json(reply)
    if not isinstance(rows, list) or len(rows) != 20:
        raise ValueError("expected 20 rows")
    if question == "tasks":
        if not all(isinstance(t, str) and t.strip() for t in rows) or len({t.strip().lower() for t in rows}) != 20:
            raise ValueError("empty or repeated task")
    elif question == "shares":
        if not all(is_number(x) and 0 <= x <= 100 for x in rows) or not 95 <= sum(rows) <= 105:
            raise ValueError("shares invalid or not summing to 95 to 105")
    else:
        for i, row in enumerate(rows, 1):
            if not isinstance(row, list) or len(row) != 7 or row[0] != i:
                raise ValueError(f"row {i} needs seven fields and its task number")
            for x in row[1:4]:
                if question == "cost" and x == "X":
                    continue
                if not (isinstance(x, list) and len(x) == 3 and all(map(is_number, x)) and 0 <= x[0] <= x[1] <= x[2]):
                    raise ValueError(f"row {i} has an invalid range")
                if (question == "time" and x[2] > 100) or (question == "cost" and x[0] <= 0):
                    raise ValueError(f"row {i} is out of bounds")
            if not all(isinstance(x, str) and x.strip() for x in row[4:]):
                raise ValueError(f"row {i} lacks a reason")
    return rows


def ask_until_valid(job, question, year, tasks, out, lock, done):
    model = TASK_MODEL if question in ("tasks", "shares") else ESTIMATE_MODEL
    for attempt in range(16):
        record = done.get((job, question, year, attempt))
        if record is None:
            text = build_prompt(job, question, year, tasks) + retry_note(question, attempt)
            record = dict(job=job, question=question, year=year, attempt=attempt, **ask_claude(text, SYSTEM, model))
            with lock:
                append_jsonl(out, record)
        try:
            return read_answer(question, record["reply"])
        except ValueError:
            continue
    raise RuntimeError(f"no valid reply for {job} {question} {year}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, metavar="OUT.jsonl")
    ap.add_argument("--jobs", nargs="+", default=list(JOBS), help="job IDs, e.g. D01 B02")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if not a.run:
        example = [f"[task {i} from the first reply]" for i in range(1, 21)]
        for question, year in (("tasks", None), ("shares", None), ("time", 2036), ("cost", 2036)):
            print(f"===== {question} {year or ''}\n{build_prompt(a.jobs[0], question, year, example)}\n")
        return
    if a.run.resolve().parent == (HERE / "data").resolve():
        ap.error("save to a new file outside data/, so that the published replies stay as they are")
    lock = threading.Lock()
    done = {(r["job"], r["question"], r["year"], r["attempt"]): r for r in read_jsonl(a.run)}

    def one_job(job):
        tasks = ask_until_valid(job, "tasks", None, None, a.run, lock, done)
        ask_until_valid(job, "shares", None, tasks, a.run, lock, done)
        for question in ("time", "cost"):
            for year in YEARS:
                ask_until_valid(job, question, year, tasks, a.run, lock, done)
        print("finished", job, flush=True)

    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(one_job, a.jobs))


if __name__ == "__main__":
    main()
