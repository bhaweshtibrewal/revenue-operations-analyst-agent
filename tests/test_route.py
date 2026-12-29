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
