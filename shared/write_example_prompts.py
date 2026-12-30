"""Write PROMPTS.md in each exercise's folder: full examples of the saved prompts, each with the reply it got.

  python3 shared/write_example_prompts.py
"""
from importlib import import_module
from pathlib import Path
import sys

TOP = Path(__file__).resolve().parent.parent
FOLDERS = ["1_task_length", "2_india_index", "3_export_prices"]
sys.path[:0] = [str(TOP / "shared"), *(str(TOP / f) for f in FOLDERS)]
from ask import read_jsonl

length, india, exports = (import_module(m) for m in ("2_ask_models", "2_ask_claude", "3_ask_claude"))


def block(text):
    return f"```text\n{text.strip()}\n```\n"


def write(folder, heading, intro, examples):
    parts = [f"# {heading}\n", intro + "\n"]
    for title, system, r, reply in examples:
        parts += [f"## {title}\n", f"Model `{r['model']}`, {r['effort']} effort.\n", "**System prompt**\n", block(system),
                  "**Prompt**\n", block(r["prompt"]), "**Reply**\n", block(reply)]
    (TOP / folder / "PROMPTS.md").write_text("\n".join(parts), encoding="utf-8")


def india_reply(file, question, year=None):
    """The first valid reply about building labourers."""
    for r in read_jsonl(TOP / "2_india_index" / "data" / file):
        if (r["job"], r["question"], r["year"]) == ("D01", question, year):
            try:
                india.read_answer(question, r["reply"])
                return r
            except ValueError:
                pass


saved = {r["key"]: r for r in read_jsonl(TOP / "1_task_length" / "data" / "replies.jsonl")}
write(FOLDERS[0], "Example prompts for the task lengths",
      "The two models got the same prompt. Codex has no separate system prompt, so for GPT that text went at the top of the "
      "prompt. All 396 prompts and replies are in [data/replies.jsonl](data/replies.jsonl).",
      [(title, length.SYSTEM, saved[key], saved[key]["result"]) for title, key in (
          ("A task from the paper, asked of Claude", f"drilling-tools|main|{length.OPUS}|1"),
          ("The same task, asked of GPT", f"drilling-tools|main|{length.GPT}|1"),
          ("The same task without the number of steps", f"drilling-tools|nosteps|{length.OPUS}|1"),
          ("A task from the website", f"napkin-fold|main|{length.OPUS}|1"))])

write(FOLDERS[1], "Example prompts for the India index",
      "These are the four questions about one job, a casual building labourer in rural India. The time and cost questions were "
      "also asked about 2026, with “Use technology available today, December 2026.” in place of the sentence about 2036. Every "
      "prompt and reply is in [data/](data).",
      [(title, r["system"], r, r["reply"]) for title, r in (
          ("What tasks make up the job?", india_reply("replies_task_lists.jsonl", "tasks")),
          ("How much time does each task take?", india_reply("replies_task_lists.jsonl", "shares")),
          ("How much time could robots save?", india_reply("replies_opus_5_6.jsonl", "time", 2036)),
          ("What would it cost?", india_reply("replies_opus_5_6.jsonl", "cost", 2036)))])

tee = {r["case"]: r for r in read_jsonl(TOP / "3_export_prices" / "data" / "replies.jsonl")
       if r["order"] == "tee" and r["round"] == 1 and r["attempt"] == 0}
write(FOLDERS[2], "Example prompts for the export prices",
      "These are the three questions about one order of cotton T-shirts, from the first of five rounds. Every prompt and reply "
      "is in [data/replies.jsonl](data/replies.jsonl).",
      [(title, tee[case]["system"], tee[case], tee[case]["reply"]) for title, case in (
          ("Prices today, with robots frozen, and with central progress", "central"),
          ("Prices with rapid progress", "rapid"),
          ("Asking for the central forecast again", "check"))])
