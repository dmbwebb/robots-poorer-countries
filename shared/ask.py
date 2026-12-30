"""Shared helpers: ask Claude one question in a clean session, and read and write the saved replies."""
import csv
import datetime as dt
import json
import os
import re
import subprocess
import tempfile


def ask_claude(prompt, system, model, effort="medium", timeout=600):
    """One question per session. No tools, web access, project files, memory or earlier conversation.

    Needs the Claude Code command-line tool, already logged in. Each call counts towards your usage or costs money.
    """
    if "CLAUDECODE" in os.environ:
        raise SystemExit("Run this from an ordinary terminal. Inside a Claude Code session, a second model gets called too.")
    command = ["claude", "-p", "--setting-sources", "", "--strict-mcp-config", "--tools", "", "--disable-slash-commands",
               "--no-session-persistence", "--output-format", "json", "--model", model, "--effort", effort,
               "--system-prompt", system]
    env = dict(os.environ, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1")
    asked = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with tempfile.TemporaryDirectory() as empty:
        run = subprocess.run(command, cwd=empty, env=env, input=prompt, text=True, capture_output=True, timeout=timeout)
    if not run.stdout.strip():
        raise RuntimeError(run.stderr[:300])
    out = json.loads(run.stdout)
    if run.returncode or out.get("is_error"):
        raise RuntimeError(str(out.get("result"))[:300])
    if list(out["modelUsage"]) != [model] or out["num_turns"] != 1:
        raise RuntimeError(f"unexpected model or extra turns: {list(out['modelUsage'])}")
    use = out["modelUsage"][model]
    return dict(model=model, effort=effort, asked_utc=asked,
                input_tokens=use["inputTokens"] + use["cacheReadInputTokens"] + use["cacheCreationInputTokens"],
                output_tokens=use["outputTokens"], thinking_tokens=use.get("thinkingTokens"),
                system=system, prompt=prompt, reply=out["result"])


def parse_json(text):
    """Read a JSON reply, with or without a Markdown code block around it."""
    return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip()))


def read_jsonl(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def append_jsonl(path, record):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
