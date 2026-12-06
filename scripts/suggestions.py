#!/usr/bin/env python3
"""Review supporter suggestions sent from the site's /suggest form, feedback and bug reports from /feedback
and mistake reports from /report (Cloudflare D1 database wts-suggestions).

Usage:
  python scripts/suggestions.py                     list new suggestions, oldest first
  python scripts/suggestions.py --all               list every suggestion, with its status
  python scripts/suggestions.py mark ID STATUS [NOTE]   STATUS: added | duplicate | rejected | new
  python scripts/suggestions.py export FILE.csv     write the new ones to a CSV (for a research run to work through)
  python scripts/suggestions.py feedback            list new feedback and bug reports (--all for every one)
  python scripts/suggestions.py fmark ID STATUS [NOTE]  STATUS: done | wontfix | new
  python scripts/suggestions.py reports             list new mistake reports (--all for every one)
  python scripts/suggestions.py rmark ID STATUS [NOTE]  STATUS: done | wontfix | new
  python scripts/suggestions.py volunteers          list new volunteer applications (--all for every one)
  python scripts/suggestions.py vmark ID STATUS [NOTE]  STATUS: accepted | declined | waitlist | new
  python scripts/suggestions.py vold                list applications that are not accepted and are over 12 months old (due for deletion)
  python scripts/suggestions.py vdelete ID          delete one application (an expired one, or on the person's request)

A suggestion is a lead, not evidence: check it against its source with the rules in skill/SKILL.md before adding
anyone, then mark it. Needs Node.js and a one-time `npx wrangler login`. ID may be the first 8 characters.
"""
import argparse, csv, json, shutil, subprocess, sys, textwrap
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = "wts-suggestions"
COLS = "id, created_at, name, country, place, links, said, page, status, review_note"


def d1(sql, *params):
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        sys.exit("npx not found: install Node.js, then run `npx wrangler login` once.")
    for p in params:  # wrangler takes one SQL string; quote values as SQL literals
        sql = sql.replace("?", "'" + str(p).replace("'", "''") + "'", 1)
    out = subprocess.run([npx, "--yes", "wrangler@4", "d1", "execute", DB, "--remote", "--json", "--command", sql],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        sys.exit(out.stderr or out.stdout)
    return json.loads(out.stdout)[0].get("results", [])


def full_id(prefix):
    rows = d1("SELECT id FROM suggestions WHERE id LIKE ?", prefix + "%")
    if len(rows) != 1:
        sys.exit(f"{len(rows)} suggestions match '{prefix}'")
    return rows[0]["id"]


def show(rows):
    for r in rows:
        print(f"\n[{r['id'][:8]}] {r['created_at'][:16].replace('T', ' ')}  {r['status'].upper()}")
        print(f"  {r['name']}  ·  {r['country']}" + (f"  ·  {r['place']}" if r.get("place") else ""))
        for link in (r.get("links") or "").splitlines():
            print(f"  {link}")
        if r.get("said"):
            print(textwrap.indent(textwrap.fill(r["said"], 100), "  > "))
        if r.get("review_note"):
            print(f"  note: {r['review_note']}")
    print(f"\n{len(rows)} suggestion(s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", default="list", choices=["list", "mark", "export", "feedback", "fmark", "reports", "rmark", "volunteers", "vmark", "vold", "vdelete"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.cmd == "list":
        where = "" if a.all else "WHERE status = 'new'"
        show(d1(f"SELECT {COLS} FROM suggestions {where} ORDER BY created_at"))
    elif a.cmd == "mark":
        if len(a.args) < 2 or a.args[1] not in ("added", "duplicate", "rejected", "new"):
            sys.exit("Usage: suggestions.py mark ID added|duplicate|rejected|new [NOTE]")
        sid = full_id(a.args[0])
        d1("UPDATE suggestions SET status = ?, review_note = ?, reviewed_at = ? WHERE id = ?", a.args[1],
           " ".join(a.args[2:]), datetime.now(timezone.utc).isoformat(timespec="seconds"), sid)
        print(f"{sid[:8]} marked {a.args[1]}")
    elif a.cmd == "feedback":
        where = "" if a.all else "WHERE status = 'new'"
        rows = d1(f"SELECT id, created_at, kind, message, page, contact, user_agent, status, review_note FROM feedback {where} ORDER BY created_at")
        for r in rows:
            print(f"\n[{r['id'][:8]}] {r['created_at'][:16].replace('T', ' ')}  {r['kind'].upper()}  {r['status'].upper()}"
                  + (f"  page {r['page']}" if r.get("page") else "") + (f"  reply to {r['contact']}" if r.get("contact") else ""))
            print(textwrap.indent(textwrap.fill(r["message"], 100), "  > "))
            if r.get("user_agent"):
                print(f"  browser: {r['user_agent']}")
            if r.get("review_note"):
                print(f"  note: {r['review_note']}")
        print(f"\n{len(rows)} message(s)")
    elif a.cmd == "fmark":
        if len(a.args) < 2 or a.args[1] not in ("done", "wontfix", "new"):
            sys.exit("Usage: suggestions.py fmark ID done|wontfix|new [NOTE]")
        found = d1("SELECT id FROM feedback WHERE id LIKE ?", a.args[0] + "%")
        if len(found) != 1:
            sys.exit(f"{len(found)} messages match '{a.args[0]}'")
        d1("UPDATE feedback SET status = ?, review_note = ?, reviewed_at = ? WHERE id = ?", a.args[1],
           " ".join(a.args[2:]), datetime.now(timezone.utc).isoformat(timespec="seconds"), found[0]["id"])
        print(f"{found[0]['id'][:8]} marked {a.args[1]}")
    elif a.cmd == "reports":
        where = "" if a.all else "WHERE status = 'new'"
        rows = d1(f"SELECT id, created_at, kind, country, entry, evidence, page, message, source_url, contact, status, review_note FROM reports {where} ORDER BY created_at")
        for r in rows:
            about = " ".join(x for x in (r.get("country"), r.get("entry"), r.get("evidence")) if x)
            print(f"\n[{r['id'][:8]}] {r['created_at'][:16].replace('T', ' ')}  {r['kind'].upper()}  {r['status'].upper()}"
                  + (f"  {about}" if about else "") + (f"  page {r['page']}" if r.get("page") else "")
                  + (f"  reply to {r['contact']}" if r.get("contact") else ""))
            print(textwrap.indent(textwrap.fill(r["message"], 100), "  > "))
            if r.get("source_url"):
                print(f"  source: {r['source_url']}")
            if r.get("review_note"):
                print(f"  note: {r['review_note']}")
        print(f"\n{len(rows)} report(s)")
    elif a.cmd == "rmark":
        if len(a.args) < 2 or a.args[1] not in ("done", "wontfix", "new"):
            sys.exit("Usage: suggestions.py rmark ID done|wontfix|new [NOTE]")
        found = d1("SELECT id FROM reports WHERE id LIKE ?", a.args[0] + "%")
        if len(found) != 1:
            sys.exit(f"{len(found)} reports match '{a.args[0]}'")
        d1("UPDATE reports SET status = ?, review_note = ?, reviewed_at = ? WHERE id = ?", a.args[1],
           " ".join(a.args[2:]), datetime.now(timezone.utc).isoformat(timespec="seconds"), found[0]["id"])
        print(f"{found[0]['id'][:8]} marked {a.args[1]}")
    elif a.cmd == "volunteers":
        where = "" if a.all else "WHERE status = 'new'"
        rows = d1(f"SELECT id, created_at, cert_code, name, email, discord, github, country, languages, roles, hours, motivation, experience, affiliations, credit, status, review_note FROM volunteer_applications {where} ORDER BY created_at")
        for r in rows:
            print(f"\n[{r['id'][:8]}] {r['created_at'][:16].replace('T', ' ')}  {r['status'].upper()}  certificate {r['cert_code']}")
            print(f"  {r['name']}  ·  {r['email']}" + (f"  ·  Discord {r['discord']}" if r.get("discord") else "") + (f"  ·  GitHub {r['github']}" if r.get("github") else ""))
            print(f"  {r.get('country') or 'place not given'}  ·  languages: {r.get('languages') or 'not given'}  ·  hours a week: {r.get('hours') or 'not given'}  ·  name on site: {r['credit']}")
            print(f"  wants to help with: {r['roles']}")
            print(textwrap.indent(textwrap.fill(r["motivation"], 100), "  > "))
            for label, key in (("experience", "experience"), ("connections", "affiliations")):
                if r.get(key):
                    print(textwrap.indent(textwrap.fill(f"{label}: {r[key]}", 100), "    "))
            if r.get("review_note"):
                print(f"  note: {r['review_note']}")
        print(f"\n{len(rows)} application(s)")
    elif a.cmd == "vmark":
        if len(a.args) < 2 or a.args[1] not in ("accepted", "declined", "waitlist", "new"):
            sys.exit("Usage: suggestions.py vmark ID accepted|declined|waitlist|new [NOTE]")
        found = d1("SELECT id FROM volunteer_applications WHERE id LIKE ?", a.args[0] + "%")
        if len(found) != 1:
            sys.exit(f"{len(found)} applications match '{a.args[0]}'")
        d1("UPDATE volunteer_applications SET status = ?, review_note = ?, reviewed_at = ? WHERE id = ?", a.args[1],
           " ".join(a.args[2:]), datetime.now(timezone.utc).isoformat(timespec="seconds"), found[0]["id"])
        print(f"{found[0]['id'][:8]} marked {a.args[1]}")
    elif a.cmd == "vold":
        cutoff = (datetime.now(timezone.utc) - timedelta(days=365)).isoformat(timespec="seconds")
        rows = d1("SELECT id, created_at, name, status FROM volunteer_applications WHERE status != 'accepted' AND created_at < ? ORDER BY created_at", cutoff)
        for r in rows:
            print(f"[{r['id'][:8]}] {r['created_at'][:10]}  {r['status'].upper()}  {r['name']}")
        print(f"{len(rows)} application(s) due for deletion" + ("  (python scripts/suggestions.py vdelete ID)" if rows else ""))
    elif a.cmd == "vdelete":
        if len(a.args) != 1:
            sys.exit("Usage: suggestions.py vdelete ID")
        found = d1("SELECT id, name FROM volunteer_applications WHERE id LIKE ?", a.args[0] + "%")
        if len(found) != 1:
            sys.exit(f"{len(found)} applications match '{a.args[0]}'")
        d1("DELETE FROM volunteer_applications WHERE id = ?", found[0]["id"])
        print(f"{found[0]['id'][:8]} deleted ({found[0]['name']})")
    elif a.cmd == "export":
        if not a.args:
            sys.exit("Usage: suggestions.py export FILE.csv")
        rows = d1(f"SELECT {COLS} FROM suggestions WHERE status = 'new' ORDER BY created_at")
        with open(a.args[0], "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=[c.strip() for c in COLS.split(",")], lineterminator="\n")
            w.writeheader(); w.writerows(rows)
        print(f"Wrote {len(rows)} new suggestion(s) to {a.args[0]}")


if __name__ == "__main__":
    sys.exit(main())
