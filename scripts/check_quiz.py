#!/usr/bin/env python3
"""Check the knowledge-test question bank (content/quiz/questions.json) against the argument pages it is drawn from.

Every question names the argument page it comes from. A question built on a number also names the page's `facts:` entry
(`fact`, the start of its label) and a string that entry's value must still contain (`check`), so a revised page that moves
a number fails here instead of leaving a wrong answer in the test.

Usage:  python scripts/check_quiz.py        exits 1 on any problem
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "content" / "quiz" / "questions.json"
ARGS = ROOT / "content" / "arguments"


def page_facts(slug):
    path = ARGS / f"{slug}.md"
    if not path.exists():
        return None
    front = path.read_text(encoding="utf-8").split("---")[1]
    return [(m.group(1).strip(), m.group(2).strip().strip('"')) for m in re.finditer(r"- label: (.*)\n\s+value: (.*)", front)]


def main():
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    problems = []
    ids, texts = set(), set()
    qs = bank["questions"]
    if not (0 < bank["pass"] <= bank["draw"] <= len(qs)):
        problems.append(f"draw {bank['draw']}, pass {bank['pass']} and {len(qs)} questions do not fit together")
    for q in qs:
        qid = q["id"]
        if qid in ids:
            problems.append(f"{qid}: duplicate id")
        ids.add(qid)
        if q["text"] in texts:
            problems.append(f"{qid}: duplicate question text")
        texts.add(q["text"])
        opt_ids = [o["id"] for o in q["options"]]
        if len(opt_ids) != len(set(opt_ids)) or not 3 <= len(opt_ids) <= 4:
            problems.append(f"{qid}: needs 3 or 4 options with distinct ids")
        if q["answer"] not in opt_ids:
            problems.append(f"{qid}: the answer {q['answer']!r} is not one of the options")
        if len({o["text"] for o in q["options"]}) != len(q["options"]):
            problems.append(f"{qid}: two options have the same text")
        if not q.get("explain"):
            problems.append(f"{qid}: no explanation")
        facts = page_facts(q["page"])
        if facts is None:
            problems.append(f"{qid}: no argument page {q['page']!r}")
            continue
        if q.get("fact"):
            hit = [v for l, v in facts if l.startswith(q["fact"])]
            if not hit:
                problems.append(f"{qid}: no fact starting {q['fact']!r} on {q['page']}")
            elif q.get("check") and q["check"].lower() not in " ".join(hit).lower():
                problems.append(f"{qid}: {q['check']!r} is no longer in the value of that fact on {q['page']} ({hit[0]!r})")
    for p in problems:
        print("PROBLEM", p)
    print(f"{len(qs)} questions, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
