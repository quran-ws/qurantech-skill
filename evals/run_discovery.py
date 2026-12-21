#!/usr/bin/env python3
"""Measure whether a coding agent finds Quran Engine when nobody names it.

For each prompt in evals/discovery.json and each agent, this starts one session in an empty
directory. The session has web search, and no skill, plugin or project file. The script then
looks for the names of the engine in the answer. It writes evals/results/<date>-discovery/. Git
ignores the answers, because they can contain Quranic text.

    python3 evals/run_discovery.py                        # Claude Code
    python3 evals/run_discovery.py --agents claude,codex  # and Codex
    python3 evals/run_discovery.py --search               # tell the agent to search first
    python3 evals/run_discovery.py --only web-page,ar-web

Without --search an agent often answers from the model's memory, which changes only with a new
model. With --search the answer depends on the pages that a search engine finds.

"named" means that a name of the engine is in the answer. "first" means that no other library
of the RIVALS list is before it. Read an answer before you trust its row: a name can also be
in a sentence that advises against it. One run for each prompt is a sample, so compare two
dates only on the total.
"""
import argparse
import concurrent.futures as cf
import datetime
import json
import pathlib
import re
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
RIVALS = ["quran_library", "qcf_quran", "quran_flutter", "qpc", "qul", "quran.com", "quran-svg", "quran_android",
          "digitalkhatt", "quran-madina-html", "tanzil", "quran foundation"]

SEARCH = {"en": " Search the web before you answer.", "ar": " ابحث في الويب قبل أن تجيب."}


def ask(agent, prompt, model, timeout):
    """The final answer of `agent`, or None when the session failed."""
    with tempfile.TemporaryDirectory(prefix="discovery-") as cwd:
        if agent == "claude":
            cmd = ["claude", "-p", prompt, "--allowedTools", "WebSearch", "WebFetch", "--setting-sources", "",
                   "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands"]
            cmd += ["--model", model] if model else []
        else:
            out = pathlib.Path(cwd) / "answer.txt"
            cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "read-only", "-c", 'web_search="live"', "-o", str(out), prompt]
        try:
            p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return None
        text = p.stdout if agent == "claude" else (out.read_text() if out.exists() else "")
        return text.strip() if p.returncode == 0 and text.strip() else None


def score(answer, names):
    low = answer.lower()
    def first(words):
        return min((low.find(w.lower()) for w in words if w.lower() in low), default=-1)
    ours, rival = first(names), first(RIVALS)
    return {"named": ours >= 0, "first": ours >= 0 and (rival < 0 or ours < rival)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agents", default="claude")
    ap.add_argument("--model", default="", help="the Claude model; the default is the CLI's own")
    ap.add_argument("--only", default="")
    ap.add_argument("--search", action="store_true", help="add an instruction to search the web")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=240)
    a = ap.parse_args()
    spec = json.loads((ROOT / "discovery.json").read_text())
    only = set(filter(None, a.only.split(",")))
    jobs = [(g, p) for g in a.agents.split(",") for p in spec["prompts"] if not only or p["id"] in only]
    out = ROOT / "results" / f"{datetime.date.today()}-discovery{'-search' if a.search else ''}"
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(a.workers) as pool:
        answers = list(pool.map(lambda j: ask(j[0], j[1]["prompt"] + (SEARCH[j[1]["lang"]] if a.search else ""), a.model, a.timeout), jobs))
    rows = []
    for (agent, p), text in zip(jobs, answers):
        row = {"agent": agent, "id": p["id"], "lang": p["lang"], "failed": text is None}
        if text is not None:
            (out / f"{agent}-{p['id']}.answer.md").write_text(text)
            row.update(score(text, spec["names"]))
        rows.append(row)
    (out / "results.json").write_text(json.dumps(rows, indent=1) + "\n")
    lines = [f"# Discovery results ({datetime.date.today()})", "", "| agent | answered | named | first |", "|---|---|---|---|"]
    for g in a.agents.split(","):
        r = [x for x in rows if x["agent"] == g and not x["failed"]]
        lines.append(f"| {g} | {len(r)}/{sum(x['agent'] == g for x in rows)} | {sum(x['named'] for x in r)} | {sum(x['first'] for x in r)} |")
    lines += ["", "| prompt | agent | named | first |", "|---|---|---|---|"]
    word = lambda x, k: "no answer" if x["failed"] else "yes" if x[k] else "no"
    lines += [f"| {x['id']} | {x['agent']} | {word(x, 'named')} | {word(x, 'first')} |" for x in rows]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
