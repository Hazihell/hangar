#!/usr/bin/env python3
"""Rate every bugfix commit not yet on staging by its Sherlock record.

Usage: python3 -I check.py [REPO] [--tip REF] [--json]
       python3 -I check.py --accept ID_OR_SHA --why "reason"   (records an exception)
       python3 -I check.py --exceptions                        (lists recorded exceptions)

Prints a table oldest first and the safe point: the newest commit such that it
and every commit below it is ✅ or · .

Exceptions are part of the flow, not a bypass. They come in these shapes:
- no app change (only docs, specs, skills, scripts, CI): rides along as ·
- reverted inside the range (the revert and the original): ride along as ·
- no Sherlock id, or a record still waiting (partial task, urgent ask): ⚠️ until
  The user accepts it once with a reason; the reason is kept in exceptions.tsv
  and shown on every later run, so nothing is decided twice or silently.
"""
import datetime
import fnmatch
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "exceptions.tsv")

BUG_OK = {"Resolved Verified", "Closed", "Resolved Deployed"}
BUG_WAIT = {"Resolved Fixed", "Pending React Build"}
TASK_OK = {"Ready to Release", "Done"}
TASK_BLOCK = {"Cancelled", "On Hold", "No Action"}
ID = re.compile(r"\b(?:fix|feat)/(\d{9})\b")
TRAILER = re.compile(r"^Sherlock:\s*(.+)$", re.M | re.I)
EXEMPT = re.compile(r"^(chore\(release\)|Merge (branch|remote-tracking branch) )")
REVERTS = re.compile(r"This reverts commit ([0-9a-f]{7,40})")
NO_SHIP = ["docs/*", "*.md", "*.spec.ts", "*.spec.tsx", "*.test.ts", "*.test.tsx",
           "e2e/*", ".agents/*", ".claude/*", ".husky/*", ".gitea/*", "scripts/*"]


def main():
    args = sys.argv[1:]
    repo, tip, as_json, accept, why = "~/Dev/99x/ola-ui", "origin/bugfix", False, None, None
    rest = []
    while args:
        a = args.pop(0)
        if a == "--tip":
            tip = args.pop(0)
        elif a == "--accept":
            accept = args.pop(0)
        elif a == "--why":
            why = args.pop(0)
        elif a == "--json":
            as_json = True
        elif a == "--exceptions":
            print(open(LEDGER).read() if os.path.exists(LEDGER) else "no exceptions recorded")
            return
        else:
            rest.append(a)
    if accept:
        if not why:
            sys.exit("--accept needs --why \"reason\": the reason is what makes it an exception and not a skip")
        with open(LEDGER, "a") as f:
            f.write(f"{accept}\t{datetime.date.today()}\t{why}\n")
        print(f"recorded exception {accept}: {why}")
        return
    repo = os.path.expanduser(rest[0] if rest else repo)
    ledger = load_ledger()

    log = git(repo, "log", "--first-parent", "--reverse", "--format=%h%x09%H%x09%ad%x09%s",
              "--date=format:%m-%d", f"origin/staging..{tip}")
    commits = [line.split("\t", 3) for line in filter(None, log.splitlines())]
    reverted = set()
    for _, full, _, _ in commits:
        body = git(repo, "log", "-1", "--format=%b", full)
        for m in REVERTS.finditer(body):
            reverted.add(m.group(1))

    rows, cache = [], {}
    for short, full, day, subject in commits:
        rows.append(rate(repo, short, full, day, subject, cache, ledger, reverted))

    safe = None
    for r in rows:
        if r["mark"] not in ("✅", "·"):
            break
        safe = r
    if as_json:
        print(json.dumps({"rows": rows, "safe": safe and safe["sha"], "tip": tip}, ensure_ascii=False))
        return
    for r in rows:
        print(f"{r['mark']} {r['sha']} {r['day']} {r['status']:<34} {r['subject'][:64]}")
    print()
    print(f"{len(rows)} commits on {tip} not on staging.")
    print(f"Safe point: {safe['sha']} {safe['subject'][:60]}" if safe else "Safe point: none (first commit is not ✅ or ·)")


def rate(repo, sha, full, day, subject, cache, ledger, reverted):
    row = {"sha": sha, "day": day, "subject": subject, "ids": [], "status": "", "mark": "·"}
    if EXEMPT.match(subject):
        row["status"] = "version/merge"
        return row
    if subject.startswith('Revert "') or any(full.startswith(r) or r.startswith(sha) for r in reverted):
        row["status"] = "reverted in range"
        return row
    files = [f for f in git(repo, "show", "--format=", "--name-only", full).splitlines() if f]
    if files and all(any(fnmatch.fnmatch(f, p) for p in NO_SHIP) for f in files):
        row["status"] = "no app change"
        return row

    body = git(repo, "log", "-1", "--format=%b", full)
    ids = ID.findall(subject)
    for t in TRAILER.findall(body):
        ids += re.findall(r"\d{9}", t)
    ids = list(dict.fromkeys(ids))
    row["ids"] = ids

    exc = ledger.get(sha) or next((ledger[i] for i in ids if i in ledger), None)
    if not ids:
        row.update(status="no Sherlock id", mark="⚠️")
    else:
        worst, label = "✅", []
        for rid in ids:
            if rid not in cache:
                cache[rid] = sherlock_status(rid)
            kind, status = cache[rid]
            m = mark(kind, status)
            label.append(f"{kind} {status}")
            worst = max(worst, m, key=["✅", "⚠️", "❌"].index)
        row.update(status="; ".join(label), mark=worst)
    if exc and row["mark"] != "✅":
        row["mark"] = "✅"
        row["status"] += f" (exception: {exc})"
    return row


def mark(kind, status):
    if kind == "bug":
        if status in BUG_OK:
            return "✅"
        return "⚠️" if status in BUG_WAIT else "❌"
    if kind == "task":
        if status in TASK_OK:
            return "✅"
        return "❌" if status in TASK_BLOCK else "⚠️"
    return "⚠️"


def load_ledger():
    out = {}
    if os.path.exists(LEDGER):
        for line in open(LEDGER):
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 3:
                out[parts[0]] = f"{parts[2]}, {parts[1]}"
    return out


def sherlock_status(rid):
    out = subprocess.run(["sherlock", "show", rid, "--json"], capture_output=True, text=True)
    if out.returncode:
        return "?", "not found"
    rec = json.loads(out.stdout)
    fields = rec.get("fields", {})
    status = fields.get("bugstatus") or fields.get("status") or {}
    return rec.get("type", "?"), status.get("title", "?")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


if __name__ == "__main__":
    main()
