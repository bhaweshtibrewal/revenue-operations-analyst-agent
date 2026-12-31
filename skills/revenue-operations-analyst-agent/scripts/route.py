#!/usr/bin/env python3
"""Simulate one lead routing rule on exported CSVs. Plans only: it never writes to a CRM.

leads.csv    columns: lead_id, email, phone, source, note
accounts.csv columns: account_id, owner, emails (semicolon list), phones (semicolon list)

Usage: route.py --leads leads.csv --accounts accounts.csv --owners "A,B" --out plan.csv [--free-mail extra.com,more.org]

A cell that is not an email or a phone number ("n/a", all zeros) never matches anybody and is noted in flags.
Exit codes: 0 plan written, 2 refused or bad input (a missing column, no leads, an output path that exists or that git would track).

It does NOT see: your live CRM, or two people who share one phone number (they match as one).
It compares the last ten digits of a phone, so a number typed without its area code does not match.
"""
import argparse
import csv
import io
import os
import pathlib
import re
import subprocess
import sys

FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com", "live.com", "icloud.com",
             "proton.me", "protonmail.com", "aol.com", "mail.com", "yandex.com", "gmx.com",
             "googlemail.co.uk", "me.com", "mac.com", "pm.me", "msn.com", "rocketmail.com", "fastmail.com", "tutanota.com",
             "web.de", "t-online.de", "orange.fr", "free.fr", "wanadoo.fr", "laposte.net", "libero.it", "btinternet.com",
             "comcast.net", "verizon.net", "att.net", "qq.com", "163.com", "126.com", "naver.com", "hanmail.net",
             "rediffmail.com", "mail.ru", "bk.ru", "uol.com.br", "bol.com.br"}
# The big ones run a domain per country: yahoo.co.uk, hotmail.fr, live.com.au.
FREE_FAMILY = re.compile(r"(yahoo|ymail|hotmail|live|outlook|gmx|yandex|aol)\.[a-z]{2,3}(\.[a-z]{2})?")
BLANK = {"", "n/a", "na", "none", "null", "unknown", "-", "no"}
EMAIL = re.compile(r"[^@\s;,<>]+@[^@\s;,<>]+")


def read_text(path):
    """The text of a file saved as UTF-8 (with or without a mark, as Excel does) or as UTF-16 with a mark."""
    with open(path, "rb") as fh:
        raw = fh.read()
    return raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")


def norm_email(e):
    """The address in lower case, or an empty string when the text is not one address."""
    e = (e or "").strip().lower()
    e = re.sub(r"^.*<(.*)>$", r"\1", e)
    return e if EMAIL.fullmatch(e) else ""


def norm_phone(p):
    """The last ten digits without an extension, or an empty string when it is no real number (all one digit)."""
    d = re.sub(r"\D", "", re.sub(r"(?i)\s*(ext\.?|extension|x|#)\s*\d+\s*$", "", p or ""))
    return d[-10:] if len(d) >= 7 and len(set(d[-7:])) > 1 else ""


def not_read(kind, text):
    return (text or "").strip().lower() not in BLANK and not (norm_email if kind == "email" else norm_phone)(text)


def is_free(d, free_mail):
    return d in free_mail or bool(FREE_FAMILY.fullmatch(d))


def domain(e):
    e = norm_email(e)
    return e.split("@", 1)[1] if "@" in e else ""


def load_accounts(rows):
    by_email, by_phone, by_domain = {}, {}, {}
    for r in rows:
        acc = {"account_id": r["account_id"], "owner": r["owner"]}
        for e in filter(None, (norm_email(x) for x in re.split(r"[;,\n]", r.get("emails") or ""))):
            by_email[e] = acc
            by_domain.setdefault(domain(e), acc)
        for p in filter(None, (norm_phone(x) for x in re.split(r"[;,\n]", r.get("phones") or ""))):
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
        flags += [f"{kind} is not readable" for kind in ("email", "phone") if not_read(kind, lead.get(kind))]
        acc = by_email.get(e) if e else None
        acc = acc or (by_phone.get(p) if p else None)
        d = domain(e)
        if acc:
            action = "task-existing"
        elif d and not is_free(d, free_mail) and d in by_domain:
            acc, action = by_domain[d], "review"
            flags.append("company domain matches a different person")
        elif not e and not p:
            plan.append({"lead_id": lead.get("lead_id", ""), "action": "drop", "account_id": "", "owner": "",
                         "task": "", "flags": "; ".join(["no email or phone"] + [f for f in flags if "readable" in f])})
            continue
        else:
            made += 1
            acc = {"account_id": f"NEW-{made}", "owner": owners[turn % len(owners)]}
            turn += 1
            action = "new-account"
            if e:
                by_email[e] = acc
                if d and not is_free(d, free_mail):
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


def safe_git(folder, *args, data=b""):
    """git for a folder that may come from somebody else: no program named in its .git/config starts (fsmonitor, hook, pager,
    signature check, fetch). Not for status, add, checkout or a diff of working files: those start the filters the config names.
    Gives return code 127 when git did not run."""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="none", LC_ALL="C")
    cmd = ["git", "--no-pager", "-C", str(folder), "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull,
           "-c", "log.showSignature=false", *args]
    try:
        return subprocess.run(cmd, input=data, capture_output=True, env=env, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return subprocess.CompletedProcess(cmd, 127, b"", b"git did not run")


def git_tracks(path):
    """True when path sits inside a git work tree and is not ignored."""
    path = pathlib.Path(path).resolve()
    folder = path.parent
    inside = safe_git(folder, "rev-parse", "--is-inside-work-tree")
    if inside.returncode == 127:  # no git on this machine: only a .git folder above would make it a repo
        return any((p / ".git").exists() for p in (folder, *folder.parents))
    if inside.returncode != 0 and b"not a git repository" not in inside.stderr:
        return True  # git could not answer, so do not write people's data here
    if inside.returncode != 0 or inside.stdout.strip() != b"true":
        return False
    return safe_git(folder, "check-ignore", "-q", str(path)).returncode != 0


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
        text = read_text(path)
    except FileNotFoundError:
        return keys
    except (OSError, UnicodeDecodeError) as e:
        print(f"note: {path} could not be read, so its answers are not used ({e})", file=sys.stderr)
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


def read_csv(path, needed, one_of):
    """Rows with column names in lower case. A missing column stops the run, because every match would fail without a word."""
    reader = csv.reader(io.StringIO(read_text(path), newline=""))
    header = [h.strip().lower() for h in next(reader, [])]
    missing = [c for c in needed if c not in header]
    if not any(c in header for c in one_of):
        missing.append(" or ".join(one_of))
    if missing:
        raise ValueError(f"{path}: missing columns: {', '.join(missing)}")
    return [dict(zip(header, r)) for r in reader if any(c.strip() for c in r)]


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--leads", required=True)
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--owners", required=True, help="comma-separated owner names, in round robin order")
    ap.add_argument("--out", required=True)
    ap.add_argument("--free-mail", action="append", default=[])
    a = ap.parse_args(argv)
    folder = pathlib.Path(a.out).resolve().parent
    if not folder.is_dir():
        print(f"error: the folder {folder} does not exist", file=sys.stderr)
        return 2
    if pathlib.Path(a.out).resolve() in (pathlib.Path(a.leads).resolve(), pathlib.Path(a.accounts).resolve()):
        print(f"refused: {a.out} is an input file. Write the plan somewhere else.", file=sys.stderr)
        return 2
    if os.path.lexists(a.out):
        print(f"refused: {a.out} is there already. Give a new name.", file=sys.stderr)
        return 2
    if git_tracks(a.out):
        print(f"refused: {a.out} would be tracked by git. Write it to an ignored folder.", file=sys.stderr)
        return 2
    try:
        leads = read_csv(a.leads, ["lead_id"], ["email", "phone"])
        accounts = read_csv(a.accounts, ["account_id", "owner"], ["emails", "phones"])
        if not leads:
            raise ValueError(f"{a.leads} has no leads, so nothing was planned")
        owners = [o.strip() for o in a.owners.split(",") if o.strip()]
        extra = {x.strip().lower().lstrip("@") for part in a.free_mail for x in part.split(",")} - {""}
        plan = route(leads, accounts, owners, FREE_MAIL | extra)
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not accounts:
        print(f"note: {a.accounts} has no accounts, so every lead looks new", file=sys.stderr)
    for r in accounts:
        for kind, column in (("email", "emails"), ("phone", "phones")):
            if any(not_read(kind, x) for x in re.split(r"[;,\n]", r.get(column) or "")):
                print(f"note: account {r['account_id']}: an entry in {column} is not readable and matches nobody", file=sys.stderr)
    with open(a.out, "x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["lead_id", "action", "account_id", "owner", "task", "flags"])
        w.writeheader()
        w.writerows(plan)
    print(" ".join(f"{k}={v}" for k, v in sorted(summary(plan).items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
