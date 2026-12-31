import contextlib
import csv
import importlib.util
import io
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("one_list", ROOT / "skills/revenue-operations-analyst-agent/scripts/one_list.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
AT = "@"  # addresses are put together here so that no real looking one stands in the repo


def run(files, *args, out=False):
    text = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(text), contextlib.redirect_stderr(text):
        argv = []
        for kind, data in files.items():
            p = pathlib.Path(tmp) / f"{kind}.csv"
            p.write_bytes(data if isinstance(data, bytes) else data.replace(" AT ", AT).encode())
            argv += ["--" + kind, str(p)]
        target = pathlib.Path(tmp) / "all.csv"
        if out:
            argv += ["--out", str(target)]
        try:
            code = w.main(argv + list(args))
        except SystemExit as e:
            code = e.code
        rows = list(csv.DictReader(io.StringIO(target.read_text()))) if target.exists() else None
    return code, text.getvalue(), rows


FORM = "email,name,date,source\na AT b.example,Ann B,2026-01-02,podcast\n"
PAID = "email,amount,date,status\na AT b.example,\"1,234.50\",2026-01-05,paid\n"


def test_empty_header_one_file_and_missing_column_stop():
    for files in ({"forms": FORM}, {"forms": FORM, "paid": ""}, {"forms": FORM, "paid": "email,amount\n"}, {"forms": FORM, "paid": "who,amount\nAnn,5\n"}):
        code, out, _ = run(files)
        assert code == 2 and "one_list:" in out, (files, out)


def test_first_source_and_money():
    code, out, rows = run({"forms": FORM, "paid": PAID}, out=True)
    assert code == 0 and "podcast                    1       1    1,234.50" in out, out
    assert len(rows) == 1 and rows[0]["paid"] == "1234.50" and rows[0]["phone"] == "" and rows[0]["first_source"] == "podcast", rows


def test_gmail_dots_and_plus_are_one_person_and_other_hosts_keep_dots():
    assert w.person_mail("A.nn+x" + AT + "googlemail.com") == w.person_mail("ann" + AT + "gmail.com")
    assert w.person_mail("a.n" + AT + "b.example") != w.person_mail("an" + AT + "b.example")
    assert w.person_mail("n/a") == ""


def test_said_stop_but_active_is_found_and_exits_1():
    crm = "email,status\nA AT B.example,contacted\n"
    for files in ({"news": "email,status\na AT b.example,unsubscribed\n", "crm": crm}, {"stop": "a AT b.example\n", "crm": crm},
                  {"stop": ("\ufeffE-Mail\nA" + AT + "b.example\n").encode(), "crm": crm}, {"news": "email,unsubscribed\na AT b.example,maybe\n", "crm": crm}):
        code, out, _ = run(files)
        assert code == 1 and "SAID STOP, STILL ACTIVE (1)" in out, (files, out)
    assert run({"stop": "email\nnot an address\n", "crm": crm})[0] == 2


def test_failed_payment_is_no_buyer_and_is_named():
    code, out, _ = run({"forms": FORM, "paid": PAID.replace(",paid", ",Failed")})
    assert "0 buyers" in out and "TRIED TO PAY, IT FAILED, NEVER PAID (1)" in out, out


def test_same_name_other_address_is_shown_not_joined():
    paid = "email,name,amount\nother AT mail.example,ann b,5\n"
    code, out, rows = run({"forms": FORM, "paid": paid}, out=True)
    assert len(rows) == 2 and "SAME NAME, TWO ADDRESSES (1)" in out and "one of them paid" in out and "IN NO OTHER LIST" not in out, out


def test_one_phone_two_addresses_is_joined_and_said():
    crm = "email,phone,status\nx AT b.example,5550-0123,new\ny AT c.example,(555) 001 23,new\n"
    code, out, rows = run({"crm": crm, "forms": FORM}, out=True)
    assert "ONE PHONE, TWO ADDRESSES (1)" in out and "TWICE IN YOUR CRM (1)" in out and len(rows) == 2, out


def test_no_address_on_the_screen():
    code, out, _ = run({"forms": FORM, "paid": PAID, "crm": "email,status\na AT b.example,new\n"})
    assert AT not in out and "Ann" not in out, out


def test_rows_that_cannot_be_read_are_named():
    code, out, _ = run({"forms": FORM + ",No Mail,2026-01-02,ad\n", "paid": PAID.replace('"1,234.50"', "lots")})
    assert code == 1 and "forms.csv line 3: no address or phone" in out and "the amount could not be read" in out, out


def test_dates_two_ways_stop():
    assert run({"forms": FORM.replace("2026-01-02", "03/04/2026"), "paid": PAID})[0] == 2
    assert run({"forms": FORM.replace("2026-01-02", "03/04/2026"), "paid": PAID}, "--dates", "dmy")[0] == 0


def test_never_over_a_file():
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()):
        a, b = pathlib.Path(tmp) / "a.csv", pathlib.Path(tmp) / "b.csv"
        a.write_text(FORM.replace(" AT ", AT)), b.write_text(PAID.replace(" AT ", AT))
        try:
            w.main(["--forms", str(a), "--paid", str(b), "--out", str(a)])
            raise AssertionError("wrote over its input")
        except SystemExit as e:
            assert e.code == 2


def test_example():
    e = ROOT / "examples"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = w.main(["--forms", str(e / "form.csv"), "--calls", str(e / "calendar.csv"), "--paid", str(e / "payments.csv"), "--news", str(e / "newsletter.csv"), "--crm", str(e / "crm.csv")])
    assert code == 1 and "27 rows are 12 people. 4 buyers." in out.getvalue(), out.getvalue()


# Independent review of 2026-12-31.
def test_free_text_on_the_screen_holds_no_address_number_or_control_code():
    form = f"email,name,date,source\na AT b.example,Ann B,2026-01-02,Told by jane{AT}corp.example\nb AT b.example,Bo B,2026-01-02,call {'555 ' * 3}\nc AT b.example,Cy B,2026-01-02,\x1b[31mred\u202eteam 2026-01-02\n"
    crm = f"email,status\na AT b.example,ask jane{AT}corp.example\n"
    code, out, rows = run({"forms": form, "paid": PAID, "crm": crm}, out=True)
    assert AT not in out and "jane" not in out and "555" not in out and "\x1b" not in out and "\u202e" not in out, out
    assert "redteam 2026-01-02" in out and out.count("hidden, see --out") == 3, out
    assert rows[0]["first_source"].startswith("Told by jane"), rows
    code, out, _ = run({"forms": f"ann,x jane{AT}corp.example\n1,2\n", "paid": PAID})
    assert code == 2 and AT not in out, out


def test_an_amount_that_can_be_read_two_ways_is_named():
    for v in ("1.234", "1.234 \u20ac", "EUR 12.500"):
        assert w.money(v) is None, v
        code, out, _ = run({"forms": FORM, "paid": PAID.replace('"1,234.50"', v)})
        assert code == 1 and "a thousand or one and a bit" in out, out
    for v, want in (("1.234,00 \u20ac", 1234), ("1,234", 1234), ("0.125", 0.125), ("12.50", 12.5), ("1234.5", 1234.5), ("1.23", 1.23)):
        assert w.money(v) == want, v
