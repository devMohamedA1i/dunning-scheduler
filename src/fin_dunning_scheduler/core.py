"""Failed-payment dunning retry schedule and state machine."""

from __future__ import annotations

from datetime import date, timedelta

BACKOFF_DAYS = [1, 3, 7, 14]
GRACE_DAYS = 7
MAX_ATTEMPTS = 4


def _to_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def next_attempt_date(failure_date, attempt, failure_code="soft_decline"):
    """attempt: 1-based count of failures so far (after this failure)."""
    base = _to_date(failure_date)
    if attempt < 1 or attempt > MAX_ATTEMPTS:
        return None
    delay = BACKOFF_DAYS[min(attempt - 1, len(BACKOFF_DAYS) - 1)]
    if failure_code in {"card_declined", "invalid_card"}:
        delay += 2
    if failure_code in {"do_not_honor", "lost_card"}:
        delay += 7
    return (base + timedelta(days=delay)).isoformat()


def schedule(failure_date, failure_code="soft_decline"):
    attempts = []
    current = _to_date(failure_date)
    code = failure_code
    for attempt in range(1, MAX_ATTEMPTS + 1):
        nxt = next_attempt_date(current.isoformat(), attempt, code)
        attempts.append({"attempt": attempt, "date": nxt})
        if nxt:
            current = _to_date(nxt)
    write_off = (current + timedelta(days=GRACE_DAYS)).isoformat() if attempts else None
    return {"attempts": attempts, "grace_days": GRACE_DAYS, "write_off_date": write_off}


class DunningState:
    def __init__(self, invoice_id):
        self.invoice_id = str(invoice_id)
        self.state = "current"
        self.failures = 0
        self.history = []

    def record_failure(self, when, code="soft_decline"):
        self.failures += 1
        nxt = next_attempt_date(when, self.failures, code)
        if self.failures > MAX_ATTEMPTS or nxt is None:
            self.state = "written_off"
        elif self.failures >= 3:
            self.state = "grace"
        else:
            self.state = "retrying"
        event = {
            "event": "failure",
            "date": str(when),
            "code": code,
            "failures": self.failures,
            "next_attempt": nxt,
            "state": self.state,
        }
        self.history.append(event)
        return event

    def record_success(self, when):
        self.state = "paid"
        self.failures = 0
        event = {"event": "success", "date": str(when), "state": self.state}
        self.history.append(event)
        return event
