#!/usr/bin/env python3
"""One list from all your exports: one row for each person, and what the separate lists hide. Standard library only, no network.

usage: one_list.py [--forms form.csv ...] [--calls calendar.csv ...] [--paid payments.csv ...] [--news newsletter.csv ...]
                   [--crm crm.csv ...] [--stop unsubscribed.csv ...] [--out private/one-list.csv] [--dates dmy|mdy]

Give at least two files. Each needs an email or a phone column. Also read when there: name, a date, source (or utm_source),
amount, status and unsubscribed. --stop is a list of people who must not be written to.

Two records are one person when the email or the phone is the same. Dots and +words in a Gmail address and +words in any
other are taken out first. The same name with two addresses is only shown as LOOK, never joined.
The screen shows people as file and line, never an address. --out writes the full list, not over a file and not where git
would keep it.
It does NOT see a person who used another address and another name, a no that was said on the phone or refunds that are not
in the export.
Exit code: 0 done, 1 done but somebody who said stop is still active or a row could not be read, 2 nothing was done.
"""
import argparse
import csv
import datetime as dt
import importlib.util
import io
import os
import re
import sys
import unicodedata

_spec = importlib.util.spec_from_file_location("route", os.path.join(os.path.dirname(os.path.abspath(__file__)), "route.py"))
route = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(route)

KINDS = ("forms", "calls", "paid", "news", "crm", "stop")
COLS = {"email": ("email", "e-mail", "email address", "e-mail address", "mail", "customer email", "invitee email", "emails", "work email", "address"),
        "phone": ("phone", "phone number", "mobile", "tel", "telephone", "phones", "whatsapp"),
        "name": ("name", "full name", "customer name", "invitee name", "contact name"),
        "first": ("first name", "firstname"), "last": ("last name", "lastname", "surname"),
        "date": ("date", "created", "created at", "created (utc)", "create date", "created date", "submitted at", "submitted", "timestamp", "start date & time",
                 "event date", "subscribed", "subscribed at", "signup date", "opt-in time", "paid at"),
        "source": ("source", "utm source", "lead source", "original source", "channel", "how did you hear about us", "how did you hear about us?"),
        "amount": ("amount", "total", "amount paid", "net", "value"), "status": ("status", "state", "subscription status", "email marketing status"),
        "out": ("unsubscribed", "opted out", "opt out", "optout", "do not contact", "unsubscribed at", "unsub time")}
GONE = re.compile(r"unsub|opt(ed)?[ -]?out|complain|do not|stop|cleaned|bounced")
BAD = re.compile(r"fail|refund|declin|cancel|void|incomplete|requires|disput")
YES, NO = ("yes", "y", "true", "1", "x"), ("", "no", "n", "false", "0", "-", "n/a", "null", "none")


PRIVATE = re.compile(r"@|\d{7}|(?:\d[\s().+-]*){9}")


def shown(text):
    """Free text of a file as the screen may show it: no control codes or hidden characters, no address and no long number."""
    text = "".join(c for c in text if unicodedata.category(c)[0] != "C")
    return "hidden, see --out" if PRIVATE.search(text) else text


def fail(message):
    print(f"one_list: {message}", file=sys.stderr)
    raise SystemExit(2)


def person_mail(value):
    e = route.norm_email(value)
    if not e:
        return ""
    user, host = e.split("@", 1)
    user = user.split("+", 1)[0] or user
    return f"{user.replace('.', '')}@gmail.com" if host in ("gmail.com", "googlemail.com") else f"{user}@{host}"


THOUSAND_OR_ONE = re.compile(r"[1-9]\d{0,2}\.\d{3}")  # 1.234 is a thousand in Berlin and one and a bit in Boston


def money(value):
    text = re.sub(r"(?i)\b(?:usd|eur|gbp|inr|aud|cad|rs)\b\.?|[\s$€£₹']", "", value or "")
    minus = text.startswith(("(", "-"))
    text = text.strip("()-")
    if THOUSAND_OR_ONE.fullmatch(text):
        return None
    if re.fullmatch(r"\d{1,3}(\.\d{3})+,\d{1,2}|\d+,\d{1,2}", text):
        text = text.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(,\d{2,3})*(\.\d+)?|\d+(\.\d+)?", text):
        text = text.replace(",", "")
    else:
        return None
    return -float(text) if minus else float(text)


def read(path, kind):
    try:
        text = route.read_text(path)
    except OSError as err:
        fail(f"cannot open {path}: {err.strerror}")
    except UnicodeDecodeError:
        fail(f"{path} is not a UTF-8 text file. Save it as CSV UTF-8")
    lines = [x for x in text.splitlines() if x.strip()]
    if not lines:
        fail(f"{path} is empty")
    rd = csv.reader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=lines[0].count))
    head, rows = None, []
    for r in rd:
        if not any(c.strip() for c in r):
            continue
        if head is None:
            names = [" ".join(c.strip().lower().replace("_", " ").split()) for c in r]
            head = {f: next(names.index(o) for o in opts if o in names) for f, opts in COLS.items() if any(o in names for o in opts)}
            if "email" not in head and "phone" not in head:
                if kind == "stop" and any(route.norm_email(c) for c in r):
                    head = {"email": next(k for k, c in enumerate(r) if route.norm_email(c))}  # a bare list with no header
                else:
                    fail(f"{path} has no email or phone column. The header read was: {', '.join(map(shown, names))[:120]}")
            else:
                continue
        rec = {f: (r[i].strip() if i < len(r) else "") for f, i in head.items()}
        rec.update(kind=kind, at=f"{os.path.basename(path)} line {rd.line_num}", file=path)
        rows.append(rec)
    if not rows:
        fail(f"{path} has a header but no rows")
    return rows


def set_dates(rows, order):
    pairs = [(int(m[1]), int(m[2])) for r in rows if (m := re.match(r"(\d{1,2})[/.\-](\d{1,2})[/.\-]\d{4}", r.get("date", "")))]
    if pairs and not order:
        one, two = max(p[0] for p in pairs), max(p[1] for p in pairs)
        order = "dmy" if one > 12 >= two else "mdy" if two > 12 >= one else None
        if not order:
            fail(f"dates like 03/04/2026 in {rows[0]['file']} can be read two ways. Run again with --dates dmy (3 April) or --dates mdy (March 4)")
    for r in rows:
        v, r["day"] = r.get("date", ""), None
        m = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?=$|[ T])", v)
        p = (m[1], m[2], m[3]) if m else None
        if not m:
            m = re.match(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})(?=$|[ T,])", v)
            p = ((m[3], m[2], m[1]) if order == "dmy" else (m[3], m[1], m[2])) if m else None
        try:
            r["day"] = dt.date(*map(int, p)) if p else None
        except ValueError:
            pass


def join(rows):
    """Groups of records that share an address or a phone."""
    top = list(range(len(rows)))

    def root(i):
        while top[i] != i:
            top[i] = top[top[i]]
            i = top[i]
        return i
    seen = {}
    for i, r in enumerate(rows):
        for key in filter(None, (r["mail"], r["tel"])):
            if key in seen:
                top[root(i)] = root(seen[key])
            else:
                seen[key] = i
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(root(i), []).append(r)
    return list(groups.values())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in KINDS:
        ap.add_argument("--" + k, nargs="+", default=[])
    ap.add_argument("--out")
    ap.add_argument("--dates", choices=("dmy", "mdy"))
    a = ap.parse_args(argv)
    files = [(k, p) for k in KINDS for p in getattr(a, k)]
    if len(files) < 2:
        fail("give at least two files, for example --forms form.csv --paid payments.csv")
    if a.out:
        if os.path.lexists(a.out):
            fail(f"{a.out} is there already. Give a new name")
        if not os.path.isdir(os.path.dirname(os.path.abspath(a.out))):
            fail(f"the folder of {a.out} does not exist")
        if route.git_tracks(a.out):
            fail(f"git would keep {a.out}. Write it to an ignored folder, it holds personal data")
    rows, odd = [], []
    for kind, path in files:
        part = read(path, kind)
        set_dates(part, a.dates)
        good = 0
        for r in part:
            r["mail"], r["tel"] = person_mail(r.get("email")), route.norm_phone(r.get("phone"))
            r["who"] = " ".join((r.get("name") or f"{r.get('first', '')} {r.get('last', '')}").lower().split())
            if not r["mail"] and not r["tel"]:
                odd.append(f"{r['at']}: no address or phone that can be read" + (". THIS PERSON SAID STOP" if kind == "stop" else ""))
                continue
            status, out = r.get("status", "").lower(), r.get("out", "").strip().lower()
            r["stop"] = kind == "stop" or bool(GONE.search(status)) or out not in NO
            if out not in NO + YES and not re.search(r"\d{4}", out):
                odd.append(f"{r['at']}: unsubscribed says {shown(out)!r}, read as yes")
            r["sum"] = 0.0
            if kind == "paid":
                v = money(r.get("amount"))
                if BAD.search(status):
                    r["sum"], r["unpaid"] = 0.0, True
                elif v is None:
                    odd.append(f"{r['at']}: the amount could not be read. Counted as a buyer with 0"
                               + (". An amount like 1.234 can be a thousand or one and a bit: write 1234 or 1.234,00" if re.search(r"\d\.\d{3}(?!\d)", r.get("amount", "")) else ""))
                else:
                    r["sum"] = v
            rows.append(r)
            good += 1
        if not good and kind == "stop":
            fail(f"{path}: nobody on this list could be read. A stop list that protects nobody stops the run")
        print(f"{kind:<6}{os.path.basename(path)}: {good} of {len(part)} rows read")
    people = join(rows)
    for g in people:
        g.sort(key=lambda r: (r["day"] or dt.date.max))
    has = lambda g, k: any(r["kind"] == k for r in g)
    buyers = [g for g in people if any(r["kind"] == "paid" and not r.get("unpaid") for r in g)]
    one = lambda g, k: next(r["at"] for r in g if r["kind"] == k)
    n = lambda count, word, many=None: f"{count} {word if count == 1 else many or word + 's'}"
    print(f"\n{len(rows)} rows are {n(len(people), 'person', 'people')}. {n(len(buyers), 'buyer')}.")

    def show(title, lines, note=""):
        if lines:
            print(f"\n{title} ({len(lines)}). {note}")
            for x in lines[:15]:
                print(f"  {x}")
            if len(lines) > 15:
                print(f"  and {len(lines) - 15} more, all in --out")
    bad = []
    for g in people:
        said = [r for r in g if r["stop"]]
        live = sorted({r["at"] for r in g if r["kind"] in ("news", "crm") and not r["stop"]})
        if said and live:
            bad.append(f"said stop in {said[0]['at']}, still active in {', '.join(live)}")
    show("1. SAID STOP, STILL ACTIVE", bad, "Take them out today, before the next message goes anywhere.")
    pays = [f"{one(g, 'paid')}: still {next(repr(shown(r.get('status') or 'open')) for r in g if r['kind'] == 'crm')} in {one(g, 'crm')}" for g in buyers if has(g, "crm") and
            not any(re.search(r"customer|won|paid|client", (r.get("status") or "").lower()) for r in g if r["kind"] == "crm")]
    tried = [f"{r['at']}, {r['day'] or 'no date'}" for g in people if g not in buyers for r in g if r["kind"] == "paid" and
             re.search(r"fail|declin|incomplete|requires", r.get("status", "").lower())]
    show("2. TRIED TO PAY, IT FAILED, NEVER PAID", tried, "The warmest people you have. Write today with a new payment link.")
    show("3. PAID, BUT YOU STILL SELL TO THEM", pays, "Mark them as customers.")
    named = {}
    for g in people:
        for w in {r["who"] for r in g if len(r["who"].split()) > 1}:
            named.setdefault(w, []).append(g)
    twin = [gs for gs in named.values() if len(gs) > 1]
    if a.crm or a.calls or a.paid:
        maybe = [g for gs in twin for g in gs]
        lost = sorted((g for g in people if has(g, "forms") and not any(has(g, k) for k in ("crm", "calls", "paid")) and not any(r["stop"] for r in g) and g not in maybe),
                      key=lambda g: g[0]["day"] or dt.date.min, reverse=True)
        show("4. ASKED, AND ARE IN NO OTHER LIST", [f"{one(g, 'forms')}" + (f", {g[0]['day']}" if g[0]["day"] else "") for g in lost], "Newest first. Did anybody answer?")
    twins = [f"{gs[0][0]['at']} and {gs[1][0]['at']}" + (": one of them paid" if any(g in buyers for g in gs) else "") for gs in twin]
    show("5. LOOK: SAME NAME, TWO ADDRESSES", twins, "Often one person who paid with another address. Not joined, you decide.")
    phone = [", ".join(sorted({r["at"] for r in g})) for g in people if len({r["mail"] for r in g if r["mail"]}) > 1]
    show("   LOOK: ONE PHONE, TWO ADDRESSES", phone, "Joined as one person. Wrong if it is the number of an office.")
    double = []
    for g in people:
        for f in {r["file"] for r in g if r["kind"] == "crm"}:
            at = [r["at"] for r in g if r["file"] == f and r["kind"] == "crm"]
            if len(at) > 1:
                double.append(" = ".join(at))
    show("6. TWICE IN YOUR CRM", double, "Keep the older one, move the notes.")

    if buyers:
        table, blind = {}, 0
        for g in buyers:
            paid = min((r["day"] for r in g if r["kind"] == "paid" and r["day"]), default=dt.date.max)
            first = next((r.get("source") for r in g if r.get("source") and r["kind"] != "paid" and (r["day"] is None or r["day"] <= paid)), "") or ""
            if not first:
                blind += 1
            t = table.setdefault(first.lower() or "not known", [0, 0.0])
            t[0] += 1
            t[1] += sum(r["sum"] for r in g)
        came = {}
        for g in people:
            s = next((r.get("source") for r in g if r.get("source") and r["kind"] != "paid"), "") or ""
            came[s.lower() or "not known"] = came.get(s.lower() or "not known", 0) + 1
        print("\n7. WHERE THE BUYERS FIRST CAME FROM, all lists together:")
        print(f"  {'source':<20}{'people':>8}{'buyers':>8}{'money':>12}")
        for s, (k, v) in sorted(table.items(), key=lambda x: (-x[1][1], x[0])):
            print(f"  {shown(s)[:19]:<20}{came.get(s, k):>8}{k:>8}{v:>12,.2f}")
        none = sorted(((c, s) for s, c in came.items() if s not in table), reverse=True)
        if none:
            print("  no buyer yet: " + ", ".join(f"{shown(s)} ({c})" for c, s in none[:8]))
        if blind:
            print(f"  For {blind} of {len(buyers)} buyers no list says where they came from. Ask them: \"How did you first hear of us?\"")
        cur = {m for r in rows if r["kind"] == "paid" for m in re.findall(r"[$€£₹]|\b[A-Z]{3}\b", r.get("amount", ""))}
        if len(cur) > 1:
            print(f"  CAREFUL: the money column adds up different currencies ({', '.join(sorted(cur))}).")
    show("NOT READ OR ODD", odd)
    if a.out:
        with open(a.out, "x", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["person", "email", "phone", "name", "first_seen", "first_source", "lists", "paid", "stop", "rows"])
            for k, g in enumerate(people, 1):
                pick = lambda f: next((r[f] for r in g if r.get(f)), "")
                safe = lambda v: "'" + v if v and v[0] in "=+-@" else v
                w.writerow([f"P{k:04d}", safe(pick("email")), safe(pick("phone")), safe(pick("name") or pick("first") + " " + pick("last")).strip(), pick("day"),
                            safe(pick("source")), " ".join(dict.fromkeys(r["kind"] for r in g)), f"{sum(r['sum'] for r in g):.2f}" if g in buyers else "",
                            "yes" if any(r["stop"] for r in g) else "", "; ".join(r["at"] for r in g)])
        print(f"\nThe full list with {n(len(people), 'person', 'people')} is in {a.out}. It holds personal data: keep it out of git and out of chats.")
    return 1 if bad or odd else 0


if __name__ == "__main__":
    sys.exit(main())
