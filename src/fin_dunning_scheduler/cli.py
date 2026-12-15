"""CLI for fin-dunning-scheduler."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import schedule


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-dunning-scheduler", description="Plan dunning retries for a failed payment."
    )
    p.add_argument("--failed-on", required=True, help="initial failure date YYYY-MM-DD")
    p.add_argument("--failure-code", default="soft_decline")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        result = schedule(args.failed_on, failure_code=args.failure_code)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"attempts={[a['date'] for a in result['attempts']]} "
            f"write_off={result['write_off_date']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
