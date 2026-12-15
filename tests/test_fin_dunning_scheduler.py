import json

from fin_dunning_scheduler import DunningState, next_attempt_date, schedule
from fin_dunning_scheduler.cli import main


def test_backoff_curve():
    assert next_attempt_date("2026-01-01", 1) == "2026-01-02"
    assert next_attempt_date("2026-01-02", 2) == "2026-01-05"
    assert next_attempt_date("2026-01-05", 3, "card_declined") == "2026-01-14"
    assert next_attempt_date("2026-01-01", 5) is None


def test_state_machine():
    state = DunningState("inv-1")
    state.record_failure("2026-01-01")
    assert state.state == "retrying"
    state.record_failure("2026-01-02")
    state.record_failure("2026-01-05")
    assert state.state == "grace"
    state.record_success("2026-01-06")
    assert state.state == "paid"
    plan = schedule("2026-01-01")
    assert len(plan["attempts"]) == 4
    assert plan["write_off_date"] > plan["attempts"][-1]["date"]


def test_cli(capsys):
    assert main(["--failed-on", "2026-01-01", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["attempts"][0]["date"] == "2026-01-02"
