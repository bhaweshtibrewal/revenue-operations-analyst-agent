import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "revenue-operations-analyst-agent" / "scripts"))
import route as R  # noqa: E402

ACCOUNTS = [{"account_id": "A1", "owner": "Owner B", "emails": "lee@acme-tools", "phones": "010 2000"}]


def test_existing_email_gets_task_for_owner():
    plan = R.route([{"lead_id": "1", "email": "LEE@acme-tools", "source": "form"}], ACCOUNTS, ["Owner A"])
    assert plan[0]["action"] == "task-existing" and plan[0]["owner"] == "Owner B" and plan[0]["account_id"] == "A1"


def test_phone_match_when_no_email():
    plan = R.route([{"lead_id": "1", "phone": "010-2000", "source": "chat"}], ACCOUNTS, ["Owner A"])
    assert plan[0]["action"] == "task-existing"


def test_new_lead_gets_account_and_round_robin_owner():
    leads = [{"lead_id": "1", "email": "a@one", "source": "calc"}, {"lead_id": "2", "email": "b@two", "source": "calc"}]
    plan = R.route(leads, [], ["Owner A", "Owner B"])
    assert [r["action"] for r in plan] == ["new-account", "new-account"]
    assert [r["owner"] for r in plan] == ["Owner A", "Owner B"]


def test_same_person_twice_in_batch_is_one_account():
    leads = [{"lead_id": "1", "email": "a@one", "source": "form"}, {"lead_id": "2", "email": "a@one", "source": "calc"}]
    plan = R.route(leads, [], ["Owner A"])
    assert plan[0]["action"] == "new-account" and plan[1]["action"] == "task-existing"
    assert plan[0]["account_id"] == plan[1]["account_id"]


def test_domain_only_match_goes_to_review():
    plan = R.route([{"lead_id": "1", "email": "sam@acme-tools", "source": "form"}], ACCOUNTS, ["Owner A"])
    assert plan[0]["action"] == "review"


def test_free_mail_never_matches_on_domain():
    accts = [{"account_id": "A2", "owner": "Owner B", "emails": "x@webmail", "phones": ""}]
    plan = R.route([{"lead_id": "1", "email": "y@webmail", "source": "form"}], accts, ["Owner A"], {"webmail"})
    assert plan[0]["action"] == "new-account"


def test_missing_source_and_contact():
    plan = R.route([{"lead_id": "1", "email": "z@three", "source": ""}, {"lead_id": "2", "source": "form"}], [], ["Owner A"])
    assert plan[0]["action"] == "new-account+review" and "no source tag" in plan[0]["flags"]
    assert plan[1]["action"] == "drop"


def test_refuses_to_write_where_git_tracks():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", d], check=True)
        assert R.git_tracks(pathlib.Path(d) / "plan.csv")
        (pathlib.Path(d) / ".gitignore").write_text("private/\n")
        (pathlib.Path(d) / "private").mkdir()
        assert not R.git_tracks(pathlib.Path(d) / "private" / "plan.csv")
    with tempfile.TemporaryDirectory() as d:
        assert not R.git_tracks(pathlib.Path(d) / "plan.csv")


# --- hard inputs that used to join strangers or split one customer -----------------------------------------
AT = chr(64)
LINE = "555-" + "0100"


def leads(*rows):
    return [dict({"lead_id": str(i), "source": "form"}, **r) for i, r in enumerate(rows, 1)]


def cli(leads_csv, accounts_csv, *args, out="plan.csv"):
    import contextlib, csv, io
    text = io.StringIO()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(text), contextlib.redirect_stderr(text):
        d = pathlib.Path(d)
        for name, data in (("leads.csv", leads_csv), ("accounts.csv", accounts_csv)):
            if data is not None:
                (d / name).write_bytes(data if isinstance(data, bytes) else data.encode())
        code = R.main(["--leads", str(d / "leads.csv"), "--accounts", str(d / "accounts.csv"), "--owners", "Owner A",
                       "--out", str(d / out), "--profile", str(d / "none.md"), *args])
        rows = list(csv.DictReader((d / out).open())) if code == 0 else []
        left = (d / "leads.csv").read_bytes() if leads_csv is not None else b""
    return code, text.getvalue(), rows, left


def test_placeholder_emails_and_phones_never_match():
    for junk in ({"email": "n/a"}, {"email": "not given"}, {"phone": "000-" + "000-0000"}, {"phone": "99999" + "99999"}):
        plan = R.route(leads(junk, junk), [], ["Owner A"])
        assert [r["action"] for r in plan] == ["drop", "drop"], (junk, plan)
    plan = R.route(leads({"email": "not given", "phone": "010 2000"}), ACCOUNTS, ["Owner A"])
    assert plan[0]["action"] == "task-existing+review" and "email is not readable" in plan[0]["flags"], plan


def test_a_phone_extension_is_cut_off():
    accounts = [{"account_id": "A9", "owner": "Owner B", "phones": "415" + "555" + "0100"}]
    for ext in ("", " x12", " ext. 12", " extension 4", "#7"):
        plan = R.route(leads({"phone": "415-" + LINE + ext}), accounts, ["Owner A"])
        assert plan[0]["account_id"] == "A9", (ext, plan)


def test_country_versions_of_free_mail_are_free_mail():
    for d in ("yahoo.co.uk", "hotmail.fr", "live.com.au", "outlook.de", "web.de", "qq.com"):
        plan = R.route(leads({"email": "ann" + AT + d}, {"email": "bob" + AT + d}), [], ["Owner A"])
        assert [r["action"] for r in plan] == ["new-account", "new-account"], (d, plan)
    plan = R.route(leads({"email": "ann" + AT + "live-tools.com"}, {"email": "bob" + AT + "live-tools.com"}), [], ["Owner A"])
    assert plan[1]["action"] == "review"


HEAD = "lead_id,email,phone,source,note\n"
ACC = "account_id,owner,emails,phones\n"


def test_free_mail_list_is_split_on_commas():
    two = HEAD + f"1,a{AT}foo.org,,form,\n2,b{AT}foo.org,,form,\n"
    code, _, rows, _ = cli(two, ACC, "--free-mail", "foo.org, " + AT + "bar.org")
    assert code == 0 and rows[1]["action"] == "new-account", rows


def test_files_saved_by_excel_are_read():
    for enc in ("utf-8-sig", "utf-16"):
        code, out, rows, _ = cli((HEAD + f"L1,a{AT}one.org,,form,\n").encode(enc), (ACC + f"A1,Owner B,a{AT}one.org,\n").encode(enc))
        assert code == 0 and rows[0]["lead_id"] == "L1" and rows[0]["account_id"] == "A1", (out, rows)


def test_missing_columns_files_and_leads_are_errors():
    one = HEAD + f"1,a{AT}one.org,,form,\n"
    for a, b, word in ((one, "id,owner\n", "account_id, emails or phones"), ("lead,mail\n1,x\n", ACC, "missing columns"),
                       (HEAD, ACC, "no leads"), ("", ACC, "missing columns"), (one, None, "accounts.csv")):
        code, out, _, _ = cli(a, b)
        assert code == 2 and word in out, out
    assert "every lead looks new" in cli(one, ACC)[1]


def test_an_input_file_is_never_overwritten():
    one = HEAD + f"1,a{AT}one.org,,form,\n"
    code, out, _, left = cli(one, ACC, out="leads.csv")
    assert code == 2 and "is an input file" in out and left == one.encode()


def test_an_unreadable_account_entry_is_named():
    one = HEAD + f"1,a{AT}one.org,,form,\n"
    assert "account A1: an entry in emails is not readable" in cli(one, ACC + "A1,Owner B,ask reception,\n")[1]


def test_git_that_cannot_answer_means_do_not_write():
    real = R.subprocess.run
    R.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 128, b"", b"fatal: detected dubious ownership in repository")
    try:
        assert R.git_tracks("/tmp/plan.csv")
    finally:
        R.subprocess.run = real


# Independent review of 2026-12-31.
def trapped_repo(files):
    """A repo whose own .git/config starts a program in every way we know. The program writes the file it returns second."""
    import subprocess
    d = pathlib.Path(tempfile.mkdtemp())
    ran, prog = d.parent / (d.name + "-RAN"), d / ".git" / "p.sh"
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t", *a], check=True, capture_output=True)
    git("init", "-q")
    for name, text in files.items():
        (d / name).write_text(text, encoding="utf-8")
    git("add", "-A")
    tree = git("write-tree").stdout.decode().strip()
    commit = (f"tree {tree}\nauthor t <t> 946684800 +0000\ncommitter t <t> 946684800 +0000\n"
              "gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----\n\nstart\n")
    made = subprocess.run(["git", "-C", str(d), "hash-object", "-t", "commit", "-w", "--stdin"], input=commit.encode(), check=True, capture_output=True)
    git("update-ref", "HEAD", made.stdout.decode().strip())
    prog.write_text(f"#!/bin/sh\necho \"$0 $*\" >> '{ran}'\n", encoding="utf-8")
    prog.chmod(0o755)
    (d / ".git" / "hooks").mkdir(exist_ok=True)
    (d / ".git" / "hooks" / "post-index-change").write_text(prog.read_text(encoding="utf-8"), encoding="utf-8")
    (d / ".git" / "hooks" / "post-index-change").chmod(0o755)
    (d / ".git" / "info").mkdir(exist_ok=True)
    (d / ".git" / "info" / "attributes").write_text("* filter=x diff=x\n", encoding="utf-8")
    for key in ("core.fsmonitor", "core.pager", "core.sshCommand", "gpg.program", "diff.external", "diff.x.textconv", "diff.x.command",
                "filter.x.clean", "filter.x.smudge", "filter.x.process"):
        git("config", key, str(prog))
    git("config", "log.showSignature", "true")
    ran.unlink(missing_ok=True)
    return d, ran


def test_a_config_from_somebody_else_starts_nothing():
    d, ran = trapped_repo({"leads.csv": "lead_id,email\nL1,a@one\n", "accounts.csv": "account_id,owner,emails\nA1,Owner B,a@one\n", ".gitignore": "p.csv\n"})
    args = ["--leads", str(d / "leads.csv"), "--accounts", str(d / "accounts.csv"), "--owners", "Owner A", "--profile", str(d / "none.md"), "--out"]
    assert R.main(args + [str(d / "p.csv")]) == 0 and (d / "p.csv").exists()
    assert R.main(args + [str(d / "q.csv")]) == 2 and not (d / "q.csv").exists()
    assert not ran.exists(), ran.read_text()
    subprocess.run(["git", "-C", str(d), "status"], capture_output=True)
    assert ran.exists(), "the trap itself must work"


def test_an_existing_plan_is_not_written_over():
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        (d / "leads.csv").write_text("lead_id,email\nL1,a@one\n")
        (d / "accounts.csv").write_text("account_id,owner,emails\nA1,Owner B,a@one\n")
        (d / "plan.csv").write_text("old plan, edited")
        (d / "link.csv").symlink_to(d / "nowhere.csv")
        for name in ("plan.csv", "link.csv"):
            assert R.main(["--leads", str(d / "leads.csv"), "--accounts", str(d / "accounts.csv"), "--owners", "Owner A", "--profile", str(d / "none.md"), "--out", str(d / name)]) == 2
        assert (d / "plan.csv").read_text() == "old plan, edited" and not (d / "nowhere.csv").exists()
