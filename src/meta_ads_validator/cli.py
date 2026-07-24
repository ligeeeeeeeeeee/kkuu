from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import ConfigurationError, load_rules
from .readers import InputError, read_plan
from .reporters import render
from .validator import validate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="meta-ads-validate",
        description="Validate a Meta advertising plan locally before launch.",
    )
    parser.add_argument("input", help="CSV or XLSX plan file")
    parser.add_argument("--sheet", help="Excel worksheet name; defaults to the active sheet")
    parser.add_argument("--rules", help="Custom JSON rules file")
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown"),
        default="text",
        dest="output_format",
        help="Report format (default: text)",
    )
    parser.add_argument("--output", help="Write the report to this path instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rules = load_rules(args.rules)
        rows = read_plan(args.input, args.sheet)
        result = validate(rows, rules, args.input)
        report = render(result, args.output_format)
        if args.output:
            Path(args.output).write_text(report, encoding="utf-8")
        else:
            sys.stdout.write(report)
        return 0 if result.passed else 1
    except (ConfigurationError, InputError, OSError) as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2
