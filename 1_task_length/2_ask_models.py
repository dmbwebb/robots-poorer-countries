"""Ask Claude Opus 5.6 and GPT-6.3 Astra how long each task takes a person using their own hands.

One task per question, two questions per task and model. The models never see the remote-control times, and the prompt
does not mention robots. There are two versions of the question:
  main     all 63 tasks; the 36 tasks from the paper come with the number of steps the paper gives
  nosteps  those 36 again, without the number of steps

This is a tidied version of the script I ran on 28 December 2026.

  python3 1_task_length/2_ask_models.py                  show four prompts, and check that this script still builds the
                                                         exact text of every prompt in the saved replies
  python3 1_task_length/2_ask_models.py --run OUT.jsonl  ask everything again (396 questions) and save to a new file
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import threading

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import append_jsonl, ask_claude, read_jsonl

OPUS, GPT = "claude-opus-5-6", "gpt-6.3-astra"
EFFORT, REPEATS, TRIES = "high", 2, 3
SYSTEM = "You estimate how long everyday physical tasks take people."


def build_prompt(task, show_steps):
    cut = "…" in task["instruction"]
    steps = task["steps"] if show_steps else None
    lines = [
        "Estimate how long an everyday physical task takes a person using their own hands.",
        "",
        "The person: an adult who already knows this room, knows where everything is and has done this kind of task "
        "before. They work at a normal, steady pace, neither rushing nor dawdling.",
        "",
        "Timing: the clock starts when the person, standing at the main work surface, begins to move. It stops when the "
        "last part of the task is done. Count walking, reaching, moving things out of the way and small corrections. Do "
        "not count time spent reading the instruction or waiting for other people."
        + (" The room has a realistic amount of everyday clutter." if task["set"] != "gello" else ""),
        "",
    ]
    if task["room"]:
        lines.append(f"Place: {task['room']}")
    if task["summary"]:
        lines.append(f"Task: {task['summary']}")
    lines.append(f"Instruction given to the person: {task['instruction']}")
    if steps:
        lines.append(f"Number of manipulation steps in the whole task, not counting walking: {steps} "
                     "(picking an object up and putting it down usually count as two steps)")
    if cut:
        lines += ["", "The instruction is cut off where it shows “…”. Estimate the time for the whole task, including "
                      "the part you cannot see."]
    lines += [
        "",
        "Give the time in seconds for a typical successful attempt (the median), and the range that would cover 8 out of "
        "10 successful attempts by people like this. Use your own judgement; do not search or use any tools.",
        "",
        'Reply with only a JSON object: {"reasoning": "<how you got there, two or three sentences>", '
        '"typical_seconds": <number>, "low_seconds": <number>, "high_seconds": <number>}',
    ]
    return "\n".join(lines)


def read_answer(text):
    """Return the three times and the reasoning, or raise ValueError if the reply breaks the requested format."""
    a = json.loads(text[text.index("{"):text.rindex("}") + 1])
    low, typical, high = (float(a[k]) for k in ("low_seconds", "typical_seconds", "high_seconds"))
    if not 0 < low <= typical <= high:
        raise ValueError("times out of order")
    return dict(typical_seconds=typical, low_seconds=low, high_seconds=high, reasoning=str(a["reasoning"]))


def ask_gpt(prompt):
    """One question per session, through the Codex command-line tool, with tools, web search and personal settings off.

    Codex adds its own standard instructions, which cannot be removed. It has no separate system prompt, so that text goes
    first. To keep your own Codex instructions out, point CODEX_HOME at an empty folder and run "codex login" there first.

    My original script also read the Codex session logs to confirm the model and that it used no tools. This one doesn't.
    """
    if "CODEX_HOME" not in os.environ:
        raise SystemExit('Set CODEX_HOME to an empty folder and run "codex login" there first')
    off = ("shell_tool", "plugins", "hooks", "apps", "browser_use", "computer_use", "memories", "multi_agent", "goals",
           "code_mode_host")
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as empty:
        answer = Path(home) / "answer.txt"
        command = ["codex", "exec", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "-C", empty,
                   "--sandbox", "read-only", "-m", GPT, "-c", f'model_reasoning_effort="{EFFORT}"',
                   "-c", 'web_search="disabled"', "-c", "skills.bundled.enabled=false",
                   "-c", "skills.include_instructions=false", *[x for name in off for x in ("--disable", name)],
                   "-o", str(answer), "-"]
        run = subprocess.run(command, cwd=empty, input=SYSTEM + "\n\n" + prompt, text=True, capture_output=True,
                             timeout=900, env=dict(os.environ, HOME=home))
        if run.returncode:
            raise RuntimeError((run.stderr or run.stdout)[-300:])
        return answer.read_text()


def all_questions():
    tasks = json.loads((HERE / "data" / "tasks_for_models.json").read_text(encoding="utf-8"))
    questions = [dict(key=f"{t['id']}|{condition}|{model}|{repeat}", id=t["id"], set=t["set"], condition=condition,
                      model=model, repeat=repeat, prompt=build_prompt(t, condition == "main"))
                 for t in tasks for condition in (("main", "nosteps") if t["set"] == "paper" else ("main",))
                 for model in (OPUS, GPT) for repeat in range(1, REPEATS + 1)]
    random.Random(1).shuffle(questions)
    return questions


def ask_until_valid(question, out, lock):
    for attempt in range(TRIES):
        started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        try:
            if question["model"] == OPUS:
                text = ask_claude(question["prompt"], SYSTEM, OPUS, EFFORT, timeout=900)["reply"]
            else:
                text = ask_gpt(question["prompt"])
            record = dict(question, effort=EFFORT, attempt=attempt, started_utc=started, **read_answer(text), result=text)
        except (ValueError, KeyError, TypeError, RuntimeError, subprocess.TimeoutExpired) as error:
            print("trying again:", question["key"], str(error)[:200], flush=True)
            continue
        with lock:
            append_jsonl(out, record)
        return
    print("no valid reply:", question["key"], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, metavar="OUT.jsonl")
    ap.add_argument("--models", nargs="+", choices=(OPUS, GPT), default=[OPUS, GPT])
    ap.add_argument("--limit", type=int, help="ask only the first few questions")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    questions = all_questions()
    if not a.run:
        for key in ("party-of-two|main", "party-of-two|nosteps", "napkin-fold|main", "gello-hat|main"):
            print(f"===== {key}\n{next(q['prompt'] for q in questions if q['key'].startswith(key))}\n")
        saved = {r["key"]: r["prompt"] for r in read_jsonl(HERE / "data" / "replies.jsonl")}
        assert saved == {q["key"]: q["prompt"] for q in questions}, "the saved prompts differ from the ones built here"
        print(f"All {len(saved)} saved prompts match.")
        return
    if a.run.resolve().parent == (HERE / "data").resolve():
        ap.error("save to a new file outside data/, so that the published replies stay as they are")
    done = {r["key"] for r in read_jsonl(a.run)}
    todo = [q for q in questions if q["key"] not in done and q["model"] in a.models][:a.limit]
    lock = threading.Lock()
    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(lambda q: ask_until_valid(q, a.run, lock), todo))


if __name__ == "__main__":
    main()
