"""CLI for data-jsonl-query."""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from pathlib import Path

from . import __version__
from .core import aggregate, stream_query


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-jsonl-query", description="Stream-filter, project, and aggregate NDJSON."
    )
    p.add_argument("input", nargs="?", default="-", type=Path)
    p.add_argument(
        "--where",
        action="append",
        default=[],
        help="clause like age>=18, status==active, name contains ada",
    )
    p.add_argument("--select", default=None, help="comma-separated fields to project")
    p.add_argument("--group-by", default=None)
    p.add_argument(
        "--agg", action="append", default=[], help="e.g. count, sum:amount, avg:amount (repeatable)"
    )
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _open_input(path):
    if str(path) == "-":
        return contextlib.nullcontext(sys.stdin)
    return open(path, encoding="utf-8")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        with _open_input(args.input) as handle:
            if args.group_by or args.agg:
                matched = stream_query(handle, clauses=args.where)
                groups = aggregate(matched, args.group_by, args.agg or ["count"])
                text = json.dumps(groups, indent=2, sort_keys=True) + "\n"
            else:
                select = (
                    [s.strip() for s in args.select.split(",") if s.strip()]
                    if args.select
                    else None
                )
                rows = stream_query(handle, clauses=args.where, select=select)
                text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {text.count(chr(10))} lines to {args.output}")
        else:
            sys.stdout.write(text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
