# fin-dunning-scheduler

Failed-payment retry and dunning state machine with escalating backoff, grace period, smart failure-code delays, and write-off. A Python package for fintech, ledgers, pricing, and risk mathematics that runs locally, with a test suite designed to pass completely offline.

## Problem

Card retries need patience calibrated to failure type. This scheduler spaces attempts (1/3/7/14 days, longer for hard declines), tracks current→retrying→grace→paid/written-off states.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Plan retries for a failure:

```bash
fin-dunning-scheduler --failed-on 2026-01-01 --failure-code card_declined --json
```

3. Python state machine:

```bash
python3 -c "from fin_dunning_scheduler import DunningState; s=DunningState('inv-1'); print(s.record_failure('2026-01-01'))"
```

## Architecture

Backoff index follows failure count with code-based bumps (`invalid_card` +2d, `do_not_honor`/`lost_card` +7d). After the 4th scheduled attempt the account enters grace (7d) then write-off; a success at any point resets to paid.

## Usage

```python
from fin_dunning_scheduler import schedule

print(schedule("2026-01-01")["write_off_date"])
```

CLI flags: required `--failed-on DATE`, `--failure-code`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
