from __future__ import annotations

import argparse
import csv
import sys

from .stats import band, pass_at_k, summarize, wilson

VALUES = {"1": True, "true": True, "pass": True, "0": False, "false": False, "fail": False}


def read_rows(path: str):
    with open(path, newline="", encoding="utf-8") as handle:
        for number, row in enumerate(csv.DictReader(handle), start=2):
            try:
                yield row["task"], row["model"], VALUES[row["passed"].strip().lower()]
            except (KeyError, AttributeError):
                raise SystemExit(f"{path}:{number}: need task, model and passed (1/0, true/false, pass/fail)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="passk", description="Summarize benchmark attempts")
    parser.add_argument("csv", help="CSV with the columns task, model, passed")
    parser.add_argument("-k", type=int, default=3)
    parser.add_argument("--low", type=float, default=0.2, help="lowest pass rate on target")
    parser.add_argument("--high", type=float, default=0.8, help="highest pass rate on target")
    args = parser.parse_args(argv)
    if args.k < 1:
        parser.error("-k must be at least 1")

    print(f"{'task':<20} {'model':<12} {'passed':>7}  {'pass@' + str(args.k):>7}  {'95% interval':<13} band")
    for s in summarize(read_rows(args.csv)):
        low, high = wilson(s.passes, s.attempts)
        at_k = f"{pass_at_k(s.passes, s.attempts, args.k):.2f}" if args.k <= s.attempts else "n/a"
        print(f"{s.task:<20} {s.model:<12} {f'{s.passes}/{s.attempts}':>7}  {at_k:>7}  "
              f"{f'{low:.2f}-{high:.2f}':<13} {band(s.passes, s.attempts, args.low, args.high)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
