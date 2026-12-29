#!/usr/bin/env python3
"""Simulate one lead routing rule on exported CSVs. Plans only: it never writes to a CRM.

leads.csv    columns: lead_id, email, phone, source, note
accounts.csv columns: account_id, owner, emails (semicolon list), phones (semicolon list)

Usage: route.py --leads leads.csv --accounts accounts.csv --owners "A,B" --out plan.csv [--free-mail extra.com]
"""
import argparse
import csv
import pathlib
import re
import subprocess
import sys

FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com", "live.com", "icloud.com",
             "proton.me", "protonmail.com", "aol.com", "mail.com", "yandex.com", "gmx.com"}


def norm_email(e):
    return (e or "").strip().lower()


def norm_phone(p):
    d = re.sub(r"\D", "", p or "")
    return d[-10:] if len(d) >= 7 else ""


def domain(e):
    e = norm_email(e)
    return e.split("@", 1)[1] if "@" in e else ""


def load_accounts(rows):
    by_email, by_phone, by_domain = {}, {}, {}
    for r in rows:
        acc = {"account_id": r["account_id"], "owner": r["owner"]}
        for e in filter(None, (norm_email(x) for x in (r.get("emails") or "").split(";"))):
            by_email[e] = acc
            by_domain.setdefault(domain(e), acc)
        for p in filter(None, (norm_phone(x) for x in (r.get("phones") or "").split(";"))):
            by_phone[p] = acc
    return by_email, by_phone, by_domain


def route(leads, accounts, owners, free_mail=FREE_MAIL):
    if not owners:
        raise ValueError("at least one owner is needed")
    by_email, by_phone, by_domain = load_accounts(accounts)
    plan, turn, made = [], 0, 0
    for lead in leads:
        e, p, src = norm_email(lead.get("email")), norm_phone(lead.get("phone")), (lead.get("source") or "").strip()
        flags = [] if src else ["no source tag"]
        acc = by_email.get(e) if e else None
        acc = acc or (by_phone.get(p) if p else None)
        d = domain(e)
        if acc:
            action = "task-existing"
        elif d and d not in free_mail and d in by_domain:
            acc, action = by_domain[d], "review"
            flags.append("company domain matches a different person")
        elif not e and not p:
            plan.append({"lead_id": lead.get("lead_id", ""), "action": "drop", "account_id": "", "owner": "",
                         "task": "", "flags": "no email or phone"})
            continue
        else:
            made += 1
            acc = {"account_id": f"NEW-{made}", "owner": owners[turn % len(owners)]}
            turn += 1
            action = "new-account"
            if e:
                by_email[e] = acc
                if d and d not in free_mail:
                    by_domain.setdefault(d, acc)
            if p:
                by_phone[p] = acc
        if flags and action != "review":
            action_out = action + "+review"
        else:
            action_out = action
        task = f"Lead from {src or 'unknown source'}: {(lead.get('note') or '').strip() or 'no message'}"
        plan.append({"lead_id": lead.get("lead_id", ""), "action": action_out, "account_id": acc["account_id"],
                     "owner": acc["owner"], "task": task, "flags": "; ".join(flags)})
    return plan


def git_tracks(path):
    """True when path sits inside a git work tree and is not ignored."""
    path = pathlib.Path(path).resolve()
    folder = path.parent
    inside = subprocess.run(["git", "-C", str(folder), "rev-parse", "--is-inside-work-tree"],
                            capture_output=True, text=True)
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        return False
    ignored = subprocess.run(["git", "-C", str(folder), "check-ignore", "-q", str(path)])
    return ignored.returncode != 0


def summary(plan):
    out = {}
    for r in plan:
        out[r["action"]] = out.get(r["action"], 0) + 1
    return out


# Self-setup: project facts from .crew/ (a flag you type wins, then the saved key, then the built-in default).
CREW_SLUG = "revenue-operations-analyst-agent"
CREW_KEYS = {'free_mail': ('--free-mail', None), 'owners': ('--owners', None)}


def _read_crew_keys(path):
    """Read `key: value` lines above the first `## ` heading of a .crew/ file. Missing file: no keys."""
    import re as _re
    keys = {}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return keys
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _re.match(r"^\s*(?:[-*]\s+)?([A-Za-z0-9_]+):\s*(.+?)\s*$", line)
        if m:
            keys[m.group(1).lower()] = m.group(2)
    return keys


def _with_crew_profile(argv):
    """Take out --profile PATH (default .crew/profile.md) and fill flags the user did not type from the saved keys."""
    import os as _os
    path, rest, i = _os.path.join(".crew", "profile.md"), [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--profile" and i + 1 < len(argv):
            path, i = argv[i + 1], i + 2
            continue
        if a.startswith("--profile="):
            path, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    keys = _read_crew_keys(path)
    keys.update(_read_crew_keys(_os.path.join(_os.path.dirname(path) or ".", CREW_SLUG + ".md")))
    for key, (flag, sub) in CREW_KEYS.items():
        subs = (sub,) if isinstance(sub, str) else tuple(sub or ())
        if key not in keys or (subs and not any(x in rest for x in subs)) or "-h" in rest or "--help" in rest:
            continue
        if any(x == flag or x.startswith(flag + "=") for x in rest):
            continue
        rest += [flag, keys[key]]
    return rest


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--leads", required=True)
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--owners", required=True, help="comma-separated owner names, in round robin order")
    ap.add_argument("--out", required=True)
    ap.add_argument("--free-mail", action="append", default=[])
    a = ap.parse_args(argv)
    if git_tracks(a.out):
        print(f"refused: {a.out} would be tracked by git. Write it to an ignored folder.", file=sys.stderr)
        return 2
    with open(a.leads, newline="", encoding="utf-8") as f:
        leads = list(csv.DictReader(f))
    with open(a.accounts, newline="", encoding="utf-8") as f:
        accounts = list(csv.DictReader(f))
    owners = [o.strip() for o in a.owners.split(",") if o.strip()]
    plan = route(leads, accounts, owners, FREE_MAIL | {x.lower() for x in a.free_mail})
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["lead_id", "action", "account_id", "owner", "task", "flags"])
        w.writeheader()
        w.writerows(plan)
    print(" ".join(f"{k}={v}" for k, v in sorted(summary(plan).items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
